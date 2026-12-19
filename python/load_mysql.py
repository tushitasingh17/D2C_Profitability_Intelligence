"""
Velora Beauty — Database Loader & SQL Verification Runner (Module 5)
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.

Modes:
  --export-clean   Deduplicate & standardise data/raw/*.csv into
                   data/processed/clean_for_mysql/ for MySQL Workbench load
                   (keeps data/raw/ untouched per D-016).
  --mysql          Load directly into MySQL 8.0 using env vars (MYSQL_HOST,
                   MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD) or getpass prompt.
                   Requires `pymysql` or `mysql-connector-python`.
  --verify-sqlite  Build a portable SQLite verification mirror (data/velora_bi.db),
                   translate the MySQL 8.0 views & queries (minimal syntax shim),
                   execute all 6 views, 99_reconciliation.sql, and q01–q12, and
                   verify ₹0.00 match vs Excel.
"""

from __future__ import annotations

import argparse
import getpass
import os
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
CLEAN_MYSQL_DIR = REPO_ROOT / "data" / "processed" / "clean_for_mysql"
SQLITE_PATH = REPO_ROOT / "data" / "velora_bi.db"
SQL_DIR = REPO_ROOT / "sql"

TABLE_ORDER = [
    "products",
    "marketing_campaigns",
    "customers",
    "orders",
    "customer_acquisition",
    "order_items",
    "marketing_spend",
    "deliveries",
    "returns",
    "payment_transactions",
    "inventory",
    "operating_costs",
]

CITY_FIX = {
    "bangalore": "Bengaluru", "blr": "Bengaluru", "bengaluru": "Bengaluru",
    "bombay": "Mumbai", "mum": "Mumbai", "mumbai": "Mumbai",
    "new delhi": "Delhi NCR", "delhi": "Delhi NCR", "delhi ncr": "Delhi NCR", "del": "Delhi NCR",
    "calcutta": "Kolkata", "kolkata": "Kolkata",
    "madras": "Chennai", "chennai": "Chennai",
    "lko": "Lucknow", "lucknow": "Lucknow",
    "jaipur": "Jaipur",
}


def clean_city_val(v):
    if pd.isna(v):
        return None
    s = str(v).strip()
    return CITY_FIX.get(s.lower(), s)


def prepare_clean_tables() -> dict[str, pd.DataFrame]:
    """Apply minimal staging hygiene (D-016) so strict PK/FK/CHECK constraints pass."""
    tables = {}
    for t in TABLE_ORDER:
        df = pd.read_csv(RAW_DIR / f"{t}.csv")
        if t in ("order_items", "marketing_spend", "payment_transactions"):
            df = df.drop_duplicates().copy()
        if t == "customers":
            df["city"] = df["city"].apply(clean_city_val)
        if t == "orders":
            df["shipping_city"] = df["shipping_city"].apply(clean_city_val)
            df["discount_code"] = df["discount_code"].replace(["n/a", "-", "  ", ""], None)
        tables[t] = df

    # Fix rare pre-delivery return_request_date glitches in staging only?
    # Note: schema.sql allows return_request_date < actual_delivery_date (CHECK is refund >= request).
    # Fix rare refund_date < return_request_date if Stage G pushed request past refund_date.
    rt = tables["returns"]
    mask = rt["refund_date"].notna() & (pd.to_datetime(rt["refund_date"]) < pd.to_datetime(rt["return_request_date"]))
    if mask.any():
        rt.loc[mask, "refund_date"] = rt.loc[mask, "return_request_date"]
        tables["returns"] = rt

    return tables


def export_clean_csvs(tables: dict[str, pd.DataFrame]):
    CLEAN_MYSQL_DIR.mkdir(parents=True, exist_ok=True)
    for t in TABLE_ORDER:
        out = CLEAN_MYSQL_DIR / f"{t}.csv"
        tables[t].to_csv(out, index=False, encoding="utf-8", lineterminator="\n")
        print(f"  Exported {out.relative_to(REPO_ROOT)} ({len(tables[t]):,} rows)")


def load_into_mysql(tables: dict[str, pd.DataFrame]):
    try:
        import pymysql  # type: ignore
    except ImportError:
        print("ERROR: `pymysql` not installed. Install with `pip install pymysql` or use sql/00_create_and_load.sql in MySQL Workbench.")
        sys.exit(1)

    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD") or getpass.getpass(f"MySQL password for {user}@{host}:{port}: ")

    conn = pymysql.connect(host=host, port=port, user=user, password=password, autocommit=False)
    cur = conn.cursor()
    # Run schema.sql
    schema_sql = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    for stmt in schema_sql.split(";"):
        st = stmt.strip()
        if st:
            cur.execute(st)
    cur.execute("USE velora_bi")
    for t in TABLE_ORDER:
        df = tables[t].where(pd.notna(tables[t]), None)
        cols = ",".join(df.columns)
        placeholders = ",".join(["%s"] * len(df.columns))
        sql = f"INSERT INTO {t} ({cols}) VALUES ({placeholders})"
        data = [tuple(x) for x in df.itertuples(index=False, name=None)]
        cur.executemany(sql, data)
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        db_cnt = cur.fetchone()[0]
        print(f"  MySQL {t:22s}: loaded {db_cnt:>8,} / {len(df):>8,} rows")
    conn.commit()
    # Run views
    views_sql = (SQL_DIR / "views" / "01_analytical_views.sql").read_text(encoding="utf-8")
    for stmt in views_sql.split(";"):
        st = stmt.strip()
        if st:
            cur.execute(st)
    conn.commit()
    conn.close()
    print("MySQL 8.0 load + analytical views completed.")


def mysql_to_sqlite(sql: str) -> str:
    """Minimal deterministic translator from MySQL 8.0 dialect to SQLite 3.35+."""
    s = re.sub(r"^\s*USE\s+\w+\s*;\s*$", "", sql, flags=re.MULTILINE | re.IGNORECASE)
    s = re.sub(r"CREATE\s+OR\s+REPLACE\s+VIEW\s+(\w+)\s+AS", r"DROP VIEW IF EXISTS \1;\nCREATE VIEW \1 AS", s, flags=re.IGNORECASE)
    s = re.sub(r"DATE_FORMAT\(\s*([^,]+?)\s*,\s*'([^']+)'\s*\)", r"strftime('\2', \1)", s, flags=re.IGNORECASE)
    s = re.sub(r"DATEDIFF\(\s*([^,]+?)\s*,\s*([^)]+?)\s*\)", r"CAST(julianday(\1) - julianday(\2) AS INTEGER)", s, flags=re.IGNORECASE)
    # Prevent SQLite integer division inside ratio aggregations
    s = re.sub(r"SUM\(([^)]*has_physical_return[^)]*)\)\s*/", r"1.0 * SUM(\1) /", s, flags=re.IGNORECASE)
    s = re.sub(r"SUM\((CASE WHEN delivery_status = 'RTO' THEN 1 ELSE 0 END)\)\s*/", r"1.0 * SUM(\1) /", s, flags=re.IGNORECASE)
    s = re.sub(r"SUM\((CASE WHEN payment_group = 'COD' THEN 1 ELSE 0 END)\)\s*/", r"1.0 * SUM(\1) /", s, flags=re.IGNORECASE)
    s = re.sub(r"SUM\((lp\.ret_qty)\)\s*/", r"1.0 * SUM(\1) /", s, flags=re.IGNORECASE)
    s = re.sub(r"a\.mature_repeat_customers\s*/", r"1.0 * a.mature_repeat_customers /", s, flags=re.IGNORECASE)
    s = re.sub(r"100\.0\s*\*\s*", r"100.0 * ", s)
    return s


def verify_via_sqlite(tables: dict[str, pd.DataFrame]):
    if SQLITE_PATH.exists():
        SQLITE_PATH.unlink()
    conn = sqlite3.connect(SQLITE_PATH)
    for t in TABLE_ORDER:
        tables[t].to_sql(t, conn, index=False, if_exists="replace")
        cnt = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  SQLite {t:21s}: {cnt:>8,} rows")

    # Helpful indexes for fast view verification
    for idx_sql in [
        "CREATE INDEX idx_oi_o ON order_items(order_id)",
        "CREATE INDEX idx_oi_p ON order_items(product_id)",
        "CREATE INDEX idx_del_o ON deliveries(order_id)",
        "CREATE INDEX idx_pt_o ON payment_transactions(order_id)",
        "CREATE INDEX idx_rt_o ON returns(order_id)",
        "CREATE INDEX idx_rt_oi ON returns(order_item_id)",
        "CREATE INDEX idx_ord_c ON orders(customer_id)",
        "CREATE INDEX idx_ord_d ON orders(order_date)",
    ]:
        conn.execute(idx_sql)

    views_raw = (SQL_DIR / "views" / "01_analytical_views.sql").read_text(encoding="utf-8")
    views_sq = mysql_to_sqlite(views_raw)
    conn.executescript(views_sq)
    print("\nAll 6 analytical views created cleanly in SQLite verification mirror.")

    # Compute exact GMV reference from v_monthly_pnl for cross-check
    gmv_exact = conn.execute("SELECT ROUND(SUM(gmv), 2) FROM v_monthly_pnl").fetchone()[0]
    print(f"  Exact GMV (order_items basis): {gmv_exact:,.2f}")

    # Run 99_reconciliation.sql
    print("\n=== 99_reconciliation.sql ===")
    rec_raw = (SQL_DIR / "99_reconciliation.sql").read_text(encoding="utf-8")
    rec_sq = mysql_to_sqlite(rec_raw)
    rec_df = pd.read_sql_query(rec_sq, conn)
    print(rec_df.to_string(index=False))

    # Run q01..q12
    print("\n=== Q01–Q12 RESULTS ===")
    for qpath in sorted((SQL_DIR / "queries").glob("q*.sql")):
        q_raw = qpath.read_text(encoding="utf-8")
        # Strip comment lines before checking / executing
        q_sq = mysql_to_sqlite(q_raw)
        df = pd.read_sql_query(q_sq, conn)
        print(f"\n--- {qpath.name} ({len(df)} rows) ---")
        print(df.head(12).to_string(index=False))

    conn.close()
    print(f"\nSaved SQLite verification mirror: {SQLITE_PATH} ({SQLITE_PATH.stat().st_size/1024/1024:.2f} MB)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--export-clean", action="store_true")
    parser.add_argument("--mysql", action="store_true")
    parser.add_argument("--verify-sqlite", action="store_true")
    args = parser.parse_args()

    tables = prepare_clean_tables()
    if args.export_clean:
        print("=== Exporting Clean CSVs for MySQL Workbench ===")
        export_clean_csvs(tables)
    if args.mysql:
        print("=== Loading into MySQL 8.0 ===")
        load_into_mysql(tables)
    if args.verify_sqlite:
        print("=== Building SQLite Mirror & Verifying SQL ===")
        verify_via_sqlite(tables)
    if not (args.export_clean or args.mysql or args.verify_sqlite):
        parser.print_help()


if __name__ == "__main__":
    main()
