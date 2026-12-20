"""
Velora Beauty — Shared KPI & Cleaning Utilities (Module 6)
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.

Single-source-of-truth Python mirror of docs/02_kpi_definitions.md,
reconciling to Excel (Module 4) and SQL views (Module 5) within ₹0.01.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
FIG_DIR = REPO_ROOT / "reports" / "figures"

SYNTH_DISCLAIMER = "SYNTHETIC DATA, NOT REAL COMPANY RESULTS — Velora Beauty (SEED = 42, Dec 2024 – Nov 2026)"

CITY_FIX_MAP = {
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mum": "Mumbai",
    "mumbai": "Mumbai",
    "new delhi": "Delhi NCR",
    "delhi": "Delhi NCR",
    "delhi ncr": "Delhi NCR",
    "del": "Delhi NCR",
    "calcutta": "Kolkata",
    "kolkata": "Kolkata",
    "madras": "Chennai",
    "chennai": "Chennai",
    "lko": "Lucknow",
    "lucknow": "Lucknow",
    "jaipur": "Jaipur",
}

TABLE_NAMES = [
    "products",
    "marketing_campaigns",
    "customers",
    "customer_acquisition",
    "orders",
    "order_items",
    "marketing_spend",
    "deliveries",
    "returns",
    "payment_transactions",
    "inventory",
    "operating_costs",
]

PALETTE = {
    "navy": "#1B365D",
    "blue": "#4C78A8",
    "teal": "#2A7B88",
    "green": "#54A24B",
    "orange": "#F58518",
    "red": "#E45756",
    "slate": "#64748B",
    "purple": "#B279A2",
}


def standardise_city(series: pd.Series) -> pd.Series:
    """Trim whitespace, normalise case, and map common Indian city aliases."""
    def _clean(v):
        if pd.isna(v):
            return "Unknown"
        s = str(v).strip()
        if not s:
            return "Unknown"
        return CITY_FIX_MAP.get(s.lower(), s)
    return series.apply(_clean)


def load_tables(source: str = "processed") -> dict[str, pd.DataFrame]:
    """Load all 12 tables from data/processed/ (default) or data/raw/."""
    base = PROCESSED_DIR if source == "processed" else RAW_DIR
    return {t: pd.read_csv(base / f"{t}.csv") for t in TABLE_NAMES}


def build_order_profitability(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Python mirror of SQL view `v_order_profitability`.
    Grain: 1 row per placed order (Completed, Returned, RTO).
    """
    prod = tables["products"]
    camp = tables["marketing_campaigns"]
    ord_ = tables["orders"]
    oi = tables["order_items"].copy()
    ms = tables["marketing_spend"].copy()
    dl = tables["deliveries"]
    rt = tables["returns"]
    pt = tables["payment_transactions"]

    oi["line_gmv"] = oi["quantity"] * oi["unit_list_price"]
    oi["line_cogs"] = oi["quantity"] * oi["unit_cost"]
    oi = oi.merge(prod[["product_id", "rto_resalable_pct"]], on="product_id", how="left")
    oi["rto_rec_cogs"] = oi["quantity"] * oi["unit_cost"] * oi["rto_resalable_pct"]

    oi_agg = oi.groupby("order_id", as_index=False).agg(
        units=("quantity", "sum"),
        gmv=("line_gmv", "sum"),
        discount_amount=("discount_amount", "sum"),
        gross_revenue=("gross_line_amount", "sum"),
        gst_amount=("gst_amount", "sum"),
        placed_net_rev=("net_line_amount", "sum"),
        gross_cogs=("line_cogs", "sum"),
        rto_recoverable_cogs=("rto_rec_cogs", "sum"),
    )

    pg_agg = pt.groupby("order_id", as_index=False)["gateway_fee"].sum()

    rt_c = rt.merge(prod[["product_id", "gst_rate", "unit_cost"]], on="product_id", how="left")
    rt_c["refund_ex_gst"] = rt_c["refund_amount"] / (1.0 + rt_c["gst_rate"])
    rt_c["resal_cogs"] = np.where(rt_c["is_resalable"] == 1, rt_c["returned_quantity"] * rt_c["unit_cost"], 0.0)
    ret_agg = rt_c.groupby("order_id", as_index=False).agg(
        refund_incl_gst=("refund_amount", "sum"),
        ret_rev_ex_gst=("refund_ex_gst", "sum"),
        resalable_ret_cogs=("resal_cogs", "sum"),
        has_physical_return=("return_status", lambda s: int((s == "Refunded").any())),
    )

    placed = ord_[ord_["order_status"].isin(["Completed", "Returned", "RTO"])].copy()
    placed = (
        placed.drop(columns=["gmv", "discount_amount", "gross_revenue", "gst_amount"])
        .merge(oi_agg, on="order_id", how="inner")
        .merge(
            dl[["order_id", "courier_partner", "shipping_zone", "delivery_status", "rto_reason", "shipping_cost", "reverse_shipping_cost", "is_late"]],
            on="order_id",
            how="inner",
        )
        .merge(pg_agg, on="order_id", how="left")
        .merge(ret_agg, on="order_id", how="left")
    )
    for col in ("gateway_fee", "refund_incl_gst", "ret_rev_ex_gst", "resalable_ret_cogs", "has_physical_return"):
        placed[col] = placed[col].fillna(0.0)

    is_rto = placed["delivery_status"] == "RTO"
    placed["ym"] = placed["order_date"].str[:7]
    placed["business_year"] = np.where(placed["order_date"] < "2025-12-01", "Year 1", "Year 2")
    placed["payment_group"] = np.where(placed["payment_method"] == "COD", "COD", "Prepaid")
    placed["rto_rev_ex_gst"] = np.where(is_rto, placed["placed_net_rev"], 0.0)
    placed["realised_net_rev"] = placed["placed_net_rev"] - placed["ret_rev_ex_gst"] - placed["rto_rev_ex_gst"]
    placed["net_cogs"] = (
        placed["gross_cogs"]
        - np.where(is_rto, placed["rto_recoverable_cogs"], 0.0)
        - placed["resalable_ret_cogs"]
    )
    placed["gross_profit"] = placed["realised_net_rev"] - placed["net_cogs"]
    placed["cm2"] = (
        placed["gross_profit"]
        - placed["channel_fee"]
        - placed["shipping_cost"]
        - placed["reverse_shipping_cost"]
        - placed["packaging_cost"]
        - placed["gateway_fee"]
    )

    # D-006 pro-rata marketing allocation within (ym, sales_channel)
    ms["ym"] = ms["spend_date"].str[:7]
    ms_c = ms.merge(camp[["campaign_id", "sales_channel_target"]], on="campaign_id", how="left")
    ms_c["sc_alloc"] = np.where(ms_c["sales_channel_target"] == "All", "Website", ms_c["sales_channel_target"])
    pool_sp = ms_c.groupby(["ym", "sc_alloc"])["spend"].sum().rename("pool_spend")
    pool_gr = placed.groupby(["ym", "sales_channel"])["gross_revenue"].sum().rename("pool_gross")
    placed = placed.merge(pool_sp, left_on=["ym", "sales_channel"], right_index=True, how="left")
    placed = placed.merge(pool_gr, left_on=["ym", "sales_channel"], right_index=True, how="left")
    placed["pool_spend"] = placed["pool_spend"].fillna(0.0)
    placed["allocated_marketing"] = placed["pool_spend"] * (placed["gross_revenue"] / placed["pool_gross"])
    placed["cm3"] = placed["cm2"] - placed["allocated_marketing"]
    return placed


def build_monthly_pnl(op: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Python mirror of SQL view `v_monthly_pnl` (24 rows)."""
    ms = tables["marketing_spend"].copy()
    ms["ym"] = ms["spend_date"].str[:7]
    opx = tables["operating_costs"].copy()
    opx["ym"] = opx["cost_month"].str[:7]

    m_ord = op.groupby(["ym", "business_year"], as_index=False).agg(
        placed_orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        discount_amount=("discount_amount", "sum"),
        gross_revenue=("gross_revenue", "sum"),
        realised_net_rev=("realised_net_rev", "sum"),
        net_cogs=("net_cogs", "sum"),
        gross_profit=("gross_profit", "sum"),
        channel_fee=("channel_fee", "sum"),
        shipping_total=("shipping_cost", lambda s: s.sum()),
        ship_rev=("reverse_shipping_cost", "sum"),
        pkg_and_pg=("packaging_cost", "sum"),
        pg_only=("gateway_fee", "sum"),
        cm2=("cm2", "sum"),
    )
    m_ord["shipping_total"] = m_ord["shipping_total"] + m_ord["ship_rev"]
    m_ord["pkg_and_pg"] = m_ord["pkg_and_pg"] + m_ord["pg_only"]
    m_ord = m_ord.drop(columns=["ship_rev", "pg_only"])

    m_ms = ms.groupby("ym", as_index=False)["spend"].sum().rename(columns={"spend": "marketing_spend"})
    m_fx = opx.loc[opx["cost_type"] == "Fixed"].groupby("ym", as_index=False)["amount"].sum().rename(columns={"amount": "fixed_costs"})
    pnl = m_ord.merge(m_ms, on="ym", how="left").merge(m_fx, on="ym", how="left").fillna(0.0)
    pnl["gross_aov"] = pnl["gross_revenue"] / pnl["placed_orders"]
    pnl["avg_discount_pct"] = pnl["discount_amount"] / pnl["gmv"]
    pnl["gross_margin_pct"] = pnl["gross_profit"] / pnl["realised_net_rev"]
    pnl["cm3"] = pnl["cm2"] - pnl["marketing_spend"]
    pnl["cm3_margin_pct"] = pnl["cm3"] / pnl["realised_net_rev"]
    pnl["operating_profit"] = pnl["cm3"] - pnl["fixed_costs"]
    return pnl.sort_values("ym").reset_index(drop=True)


def build_sku_profitability(op: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Python mirror of SQL view `v_sku_profitability` (36 rows)."""
    prod = tables["products"]
    oi = tables["order_items"].copy()
    rt = tables["returns"]
    inv = tables["inventory"]

    rt_c = rt.merge(prod[["product_id", "gst_rate", "unit_cost"]], on="product_id", how="left")
    rt_c["ret_rev_ex"] = rt_c["refund_amount"] / (1.0 + rt_c["gst_rate"])
    rt_c["resal_cogs"] = np.where(rt_c["is_resalable"] == 1, rt_c["returned_quantity"] * rt_c["unit_cost"], 0.0)

    rt_line = rt_c[rt_c["order_item_id"].notna()].groupby("order_item_id", as_index=False).agg(
        ret_qty=("returned_quantity", "sum"),
        ret_rev_ex=("ret_rev_ex", "sum"),
        resal_cogs=("resal_cogs", "sum"),
    )
    gw_prod = rt_c[rt_c["order_item_id"].isna()].groupby("product_id", as_index=False).agg(
        gw_rev_ex=("ret_rev_ex", "sum"),
        gw_resal_cogs=("resal_cogs", "sum"),
    )

    oi_p = oi.merge(
        op[["order_id", "delivery_status", "gross_revenue", "channel_fee", "shipping_cost",
            "reverse_shipping_cost", "packaging_cost", "gateway_fee", "allocated_marketing"]],
        on="order_id",
        how="inner",
    ).merge(prod[["product_id", "rto_resalable_pct"]], on="product_id", how="left")
    oi_p = oi_p.merge(rt_line, on="order_item_id", how="left").fillna({"ret_qty": 0.0, "ret_rev_ex": 0.0, "resal_cogs": 0.0})

    share = oi_p["gross_line_amount"] / oi_p["gross_revenue"]
    is_rto = oi_p["delivery_status"] == "RTO"
    oi_p["del_qty"] = np.where(oi_p["delivery_status"] == "Delivered", oi_p["quantity"], 0)
    oi_p["line_gmv"] = oi_p["quantity"] * oi_p["unit_list_price"]
    oi_p["line_net_rev"] = oi_p["net_line_amount"] - oi_p["ret_rev_ex"] - np.where(is_rto, oi_p["net_line_amount"], 0.0)
    oi_p["line_net_cogs"] = (
        oi_p["quantity"] * oi_p["unit_cost"]
        - np.where(is_rto, oi_p["quantity"] * oi_p["unit_cost"] * oi_p["rto_resalable_pct"], 0.0)
        - oi_p["resal_cogs"]
    )
    oi_p["line_fees"] = share * (oi_p["channel_fee"] + oi_p["shipping_cost"] + oi_p["reverse_shipping_cost"] + oi_p["packaging_cost"] + oi_p["gateway_fee"])
    oi_p["line_mkt"] = share * oi_p["allocated_marketing"]

    agg = oi_p.groupby("product_id", as_index=False).agg(
        units_sold=("quantity", "sum"),
        delivered_units=("del_qty", "sum"),
        returned_units=("ret_qty", "sum"),
        gmv=("line_gmv", "sum"),
        discount_amount=("discount_amount", "sum"),
        gross_revenue=("gross_line_amount", "sum"),
        realised_net_rev=("line_net_rev", "sum"),
        net_cogs=("line_net_cogs", "sum"),
        fees_and_fulfilment=("line_fees", "sum"),
        allocated_marketing=("line_mkt", "sum"),
    )
    agg = agg.merge(gw_prod, on="product_id", how="left").fillna({"gw_rev_ex": 0.0, "gw_resal_cogs": 0.0})
    agg["realised_net_rev"] -= agg["gw_rev_ex"]
    agg["net_cogs"] -= agg["gw_resal_cogs"]
    agg["gross_profit"] = agg["realised_net_rev"] - agg["net_cogs"]
    agg["cm3"] = agg["gross_profit"] - agg["fees_and_fulfilment"] - agg["allocated_marketing"]
    agg["cm3_margin_pct"] = agg["cm3"] / agg["realised_net_rev"]
    agg["sku_return_rate"] = agg["returned_units"] / agg["delivered_units"]
    agg["avg_discount_pct"] = agg["discount_amount"] / agg["gmv"]

    inv_a = inv.groupby("product_id", as_index=False).agg(
        stockout_days=("stockout_days", "sum"),
        expired_units=("units_damaged_expired", "sum"),
    )
    pump_a = rt.loc[rt["return_reason"] == "Pump / Packaging Defect"].groupby("product_id")["returned_quantity"].sum()

    out = prod[["product_id", "product_name", "category", "list_price", "unit_cost"]].merge(agg, on="product_id", how="inner").merge(inv_a, on="product_id", how="left")
    out["pump_defect_units"] = out["product_id"].map(pump_a).fillna(0).astype(int)
    out["pump_defect_pct"] = out["pump_defect_units"] / out["delivered_units"]
    return out.sort_values("cm3", ascending=False).reset_index(drop=True)


def compute_headline_kpis(op: pd.DataFrame, pnl: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> dict[str, float]:
    """Compute canonical headline KPIs for cross-tool reconciliation."""
    n_disp = len(op)
    n_rto = int((op["delivery_status"] == "RTO").sum())
    n_del = int((op["delivery_status"] == "Delivered").sum())
    n_ret = int(op["has_physical_return"].sum())
    comp_cnt = op.loc[op["order_status"] == "Completed"].groupby("customer_id").size()
    acq = tables["customer_acquisition"]
    mat_ids = set(acq.loc[acq["acquisition_date"] <= "2026-05-31", "customer_id"])
    comp_mat = comp_cnt[comp_cnt.index.isin(mat_ids)]

    return {
        "placed_orders": float(len(op)),
        "total_customers": float(len(tables["customers"])),
        "gmv": float(pnl["gmv"].sum()),
        "gross_revenue": float(pnl["gross_revenue"].sum()),
        "realised_net_rev": float(pnl["realised_net_rev"].sum()),
        "net_cogs": float(pnl["net_cogs"].sum()),
        "gross_profit": float(pnl["gross_profit"].sum()),
        "cm2": float(pnl["cm2"].sum()),
        "marketing_spend": float(pnl["marketing_spend"].sum()),
        "cm3": float(pnl["cm3"].sum()),
        "fixed_costs": float(pnl["fixed_costs"].sum()),
        "operating_profit": float(pnl["operating_profit"].sum()),
        "rto_rate": n_rto / n_disp,
        "return_rate": n_ret / n_del,
        "mature_repeat_rate": float((comp_mat >= 2).sum() / (comp_mat >= 1).sum()),
    }


def compute_rto_rate(df: pd.DataFrame) -> float:
    return float((df["delivery_status"] == "RTO").sum() / len(df)) if len(df) else 0.0


def compute_return_rate(df: pd.DataFrame) -> float:
    deliv = df[df["delivery_status"] == "Delivered"]
    return float(deliv["has_physical_return"].sum() / len(deliv)) if len(deliv) else 0.0


def compute_cohort_matrix(orders_df: pd.DataFrame, acq_df: pd.DataFrame, max_cohort: str = "2026-05") -> tuple[pd.DataFrame, pd.Series]:
    """Return retention % matrix (cohort_month x M0..M12) and cohort sizes."""
    cohorts = acq_df[["customer_id", "acquisition_date"]].copy()
    cohorts["cohort_month"] = cohorts["acquisition_date"].str[:7]
    cohorts = cohorts[cohorts["cohort_month"] <= max_cohort].copy()
    cohort_sizes = cohorts.groupby("cohort_month")["customer_id"].nunique()

    comp = orders_df.loc[orders_df["order_status"] == "Completed", ["customer_id", "order_date"]].copy()
    comp["order_ym"] = comp["order_date"].str[:7]
    merged = cohorts.merge(comp, on="customer_id", how="inner")
    c_p = pd.PeriodIndex(merged["cohort_month"], freq="M")
    o_p = pd.PeriodIndex(merged["order_ym"], freq="M")
    merged["m_offset"] = (o_p - c_p).map(lambda x: x.n)
    merged = merged[(merged["m_offset"] >= 0) & (merged["m_offset"] <= 12)]

    counts = merged.groupby(["cohort_month", "m_offset"])["customer_id"].nunique().unstack(fill_value=0)
    ret_pct = counts.div(cohort_sizes, axis=0) * 100.0
    # Mask future unobserved months per cohort relative to 2026-11
    end_p = pd.Period("2026-11", freq="M")
    for cm in ret_pct.index:
        max_obs = (end_p - pd.Period(cm, freq="M")).n
        for m in ret_pct.columns:
            if m > max_obs:
                ret_pct.loc[cm, m] = np.nan
    return ret_pct, cohort_sizes


def apply_chart_style(ax, title: str, xlabel: str = "", ylabel: str = ""):
    ax.set_title(title, fontsize=11, fontweight="bold", loc="left", pad=10, color=PALETTE["navy"])
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.tick_params(labelsize=8.5)


def finalize_and_save(fig, filename: str):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.text(0.01, 0.005, f"Velora Beauty | {SYNTH_DISCLAIMER}", fontsize=7, color="#666666", style="italic")
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    out = FIG_DIR / filename
    fig.savefig(out, dpi=140, bbox_inches="tight")
    return out
