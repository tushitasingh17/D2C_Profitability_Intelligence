"""
Velora Beauty — Module 4 Excel Analysis Workbook Builder
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.

Reads immutable data/raw/*.csv, cleans duplicates & messy city spellings in memory
(leaving data/raw/ untouched), builds 100%-coverage aggregated Excel Tables (no sampling),
and writes excel/Velora_Excel_Analysis.xlsx with LIVE classic Excel formulas
(SUMIFS, INDEX/MATCH, RANK, IF, IFERROR), conditional formatting, charts, and
a Checks reconciliation sheet (target diff = ₹0.00).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
EXCEL_DIR = REPO_ROOT / "excel"
EXCEL_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = EXCEL_DIR / "Velora_Excel_Analysis.xlsx"

SYNTH_NOTE = "SYNTHETIC DATA, NOT REAL COMPANY RESULTS — Fictional Indian D2C Brand (SEED = 42, Dec 2024 – Nov 2026)"

# =============================================================================
# STYLE PALETTE (Restrained navy/slate financial modelling theme)
# =============================================================================
NAVY = "1B365D"
SLATE = "334E68"
TEAL = "2A7B88"
LIGHT_BG = "F0F4F8"
ZEBRA_BG = "F8FAFC"
INPUT_BG = "FFF9DB"
GREEN_BG = "E6F4EA"
RED_BG = "FCE8E6"
AMBER_BG = "FEF3C7"
BORDER_CLR = "CBD5E1"

thin_side = Side(style="thin", color=BORDER_CLR)
med_navy = Side(style="medium", color=NAVY)
thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
total_border = Border(top=Side(style="thin", color=NAVY), bottom=Side(style="double", color=NAVY), left=thin_side, right=thin_side)

F_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
F_SUB = Font(name="Calibri", size=9, italic=True, color="E2E8F0")
F_HDR = Font(name="Calibri", size=9.5, bold=True, color="FFFFFF")
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_BODY = Font(name="Calibri", size=9.5, color="000000")
F_INPUT = Font(name="Calibri", size=9.5, bold=True, color="0000FF")   # IB standard: Blue = input
F_LINK = Font(name="Calibri", size=9.5, color="008000")                # Green = cross-sheet link
F_BOLD = Font(name="Calibri", size=9.5, bold=True, color="000000")
F_KPI_LBL = Font(name="Calibri", size=8.5, bold=True, color="475569")
F_KPI_VAL = Font(name="Calibri", size=14, bold=True, color=NAVY)
F_NOTE = Font(name="Calibri", size=8.5, italic=True, color="475569")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_SLATE = PatternFill("solid", fgColor=SLATE)
FILL_LIGHT = PatternFill("solid", fgColor=LIGHT_BG)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA_BG)
FILL_INPUT = PatternFill("solid", fgColor=INPUT_BG)
FILL_GREEN = PatternFill("solid", fgColor=GREEN_BG)
FILL_RED = PatternFill("solid", fgColor=RED_BG)
FILL_AMBER = PatternFill("solid", fgColor=AMBER_BG)

FMT_INR = '₹#,##0;-"₹"#,##0;"-"'
FMT_INR_DEC = '₹#,##0.00;-"₹"#,##0.00;"-"'
FMT_INR_L = '₹#,##0.0"L";-"₹"#,##0.0"L";"-"'
FMT_INT = "#,##0"
FMT_PCT = "0.0%"
FMT_PCT2 = "0.00%"
FMT_MULT = '0.00"x"'

CITY_FIX = {
    "bangalore": "Bengaluru", "blr": "Bengaluru", "bengaluru": "Bengaluru",
    "bombay": "Mumbai", "mum": "Mumbai", "mumbai": "Mumbai",
    "new delhi": "Delhi NCR", "delhi": "Delhi NCR", "delhi ncr": "Delhi NCR", "del": "Delhi NCR",
    "calcutta": "Kolkata", "kolkata": "Kolkata",
    "madras": "Chennai", "chennai": "Chennai",
    "lko": "Lucknow", "lucknow": "Lucknow",
    "jaipur": "Jaipur",
}


def clean_city(series: pd.Series) -> pd.Series:
    def _fix(v):
        if pd.isna(v):
            return "Unknown"
        s = str(v).strip()
        return CITY_FIX.get(s.lower(), s)
    return series.apply(_fix)


def add_banner(ws, max_col: int, title: str, subtitle: str | None = None):
    ws.views.sheetView[0].showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.font = F_TITLE
    c1.fill = FILL_NAVY
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    sub_txt = f"{SYNTH_NOTE}" + (f"  |  {subtitle}" if subtitle else "")
    c2 = ws.cell(2, 1, sub_txt)
    c2.font = F_SUB
    c2.fill = FILL_SLATE
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 17


def style_header_row(ws, row: int, start_col: int, headers: list[str], fill=FILL_NAVY):
    for j, h in enumerate(headers, start=start_col):
        cell = ws.cell(row, j, h)
        cell.font = F_HDR
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border
    ws.row_dimensions[row].height = 26


def add_excel_table(ws, ref: str, name: str):
    tbl = Table(displayName=name, ref=ref)
    tbl.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(tbl)


def auto_width(ws, col_widths: dict[int, float]):
    for col_idx, w in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = w


# =============================================================================
# DATA PREPARATION (100% coverage of 24 months, exact reconciliation)
# =============================================================================
def prepare_extracts():
    prod = pd.read_csv(RAW_DIR / "products.csv")
    camp = pd.read_csv(RAW_DIR / "marketing_campaigns.csv")
    cust = pd.read_csv(RAW_DIR / "customers.csv")
    acq = pd.read_csv(RAW_DIR / "customer_acquisition.csv")
    ord_ = pd.read_csv(RAW_DIR / "orders.csv")
    oi = pd.read_csv(RAW_DIR / "order_items.csv").drop_duplicates().copy()
    ms = pd.read_csv(RAW_DIR / "marketing_spend.csv").drop_duplicates().copy()
    dl = pd.read_csv(RAW_DIR / "deliveries.csv")
    rt = pd.read_csv(RAW_DIR / "returns.csv")
    pt = pd.read_csv(RAW_DIR / "payment_transactions.csv").drop_duplicates().copy()
    inv = pd.read_csv(RAW_DIR / "inventory.csv")
    opx = pd.read_csv(RAW_DIR / "operating_costs.csv")

    ord_["city_clean"] = clean_city(ord_["shipping_city"])
    placed = ord_[ord_["order_status"].isin(["Completed", "Returned", "RTO"])].copy()
    placed = placed.merge(
        dl[["order_id", "delivery_status", "shipping_cost", "reverse_shipping_cost", "is_late"]],
        on="order_id", how="left",
    )

    oi["line_gmv"] = oi["quantity"] * oi["unit_list_price"]
    oi["line_cogs"] = oi["quantity"] * oi["unit_cost"]
    oi = oi.merge(prod[["product_id", "rto_resalable_pct", "category", "product_name"]], on="product_id", how="left")
    oi["rto_rec"] = oi["quantity"] * oi["unit_cost"] * oi["rto_resalable_pct"]

    oi_ord = oi.groupby("order_id", as_index=False).agg(
        oi_gmv=("line_gmv", "sum"),
        oi_disc=("discount_amount", "sum"),
        oi_gross=("gross_line_amount", "sum"),
        oi_gst=("gst_amount", "sum"),
        oi_net=("net_line_amount", "sum"),
        oi_cogs=("line_cogs", "sum"),
        oi_rto_rec=("rto_rec", "sum"),
        units=("quantity", "sum"),
    )

    pg_ord = pt.groupby("order_id", as_index=False)["gateway_fee"].sum()

    rt_c = rt.merge(prod[["product_id", "gst_rate", "unit_cost"]], on="product_id", how="left")
    rt_c["refund_ex_gst"] = rt_c["refund_amount"] / (1.0 + rt_c["gst_rate"])
    rt_c["resal_cogs"] = np.where(rt_c["is_resalable"] == 1, rt_c["returned_quantity"] * rt_c["unit_cost"], 0.0)
    ret_ord = rt_c.groupby("order_id", as_index=False).agg(
        refund_incl=("refund_amount", "sum"),
        refund_ex_gst=("refund_ex_gst", "sum"),
        resal_ret_cogs=("resal_cogs", "sum"),
        ret_order_flag=("return_status", lambda s: int((s == "Refunded").any())),
    )

    placed = (
        placed.merge(oi_ord, on="order_id", how="left")
        .merge(pg_ord, on="order_id", how="left")
        .merge(ret_ord, on="order_id", how="left")
    )
    for col in ("gateway_fee", "refund_incl", "refund_ex_gst", "resal_ret_cogs", "ret_order_flag"):
        placed[col] = placed[col].fillna(0.0)

    is_rto = placed["delivery_status"] == "RTO"
    placed["rto_flag"] = is_rto.astype(int)
    placed["delivered_flag"] = (placed["delivery_status"] == "Delivered").astype(int)
    placed["cod_flag"] = (placed["payment_method"] == "COD").astype(int)
    placed["rto_rev_ex_gst"] = np.where(is_rto, placed["oi_net"], 0.0)
    placed["rto_cogs_rec"] = np.where(is_rto, placed["oi_rto_rec"], 0.0)
    placed["realised_net_rev"] = placed["oi_net"] - placed["refund_ex_gst"] - placed["rto_rev_ex_gst"]
    placed["net_cogs"] = placed["oi_cogs"] - placed["rto_cogs_rec"] - placed["resal_ret_cogs"]
    placed["gross_profit"] = placed["realised_net_rev"] - placed["net_cogs"]
    placed["cm2"] = (
        placed["gross_profit"] - placed["channel_fee"] - placed["shipping_cost"]
        - placed["reverse_shipping_cost"] - placed["packaging_cost"] - placed["gateway_fee"]
    )
    placed["month"] = placed["order_date"].str[:7]
    placed["year_lbl"] = np.where(placed["order_date"] < "2025-12-01", "Year 1", "Year 2")

    # Mark new vs returning order
    first_oids = set(acq["first_order_id"].dropna())
    placed["is_new_order"] = placed["order_id"].isin(first_oids).astype(int)

    # Marketing spend allocated to (month, sales_channel) per D-006
    ms["month"] = ms["spend_date"].str[:7]
    ms_c = ms.merge(camp[["campaign_id", "sales_channel_target"]], on="campaign_id", how="left")
    ms_c["sc_alloc"] = np.where(ms_c["sales_channel_target"] == "All", "Website", ms_c["sales_channel_target"])
    pool_sp = ms_c.groupby(["month", "sc_alloc"])["spend"].sum().rename("pool_spend")
    pool_gr = placed.groupby(["month", "sales_channel"])["oi_gross"].sum().rename("pool_gross")

    # Assert every spend pool has placed orders
    assert set(pool_sp.index).issubset(set(pool_gr.index)), "Spend pool missing placed orders!"

    placed = placed.merge(pool_sp, left_on=["month", "sales_channel"], right_index=True, how="left")
    placed = placed.merge(pool_gr, left_on=["month", "sales_channel"], right_index=True, how="left")
    placed["pool_spend"] = placed["pool_spend"].fillna(0.0)
    placed["alloc_mkt"] = placed["pool_spend"] * (placed["oi_gross"] / placed["pool_gross"])
    placed["cm3"] = placed["cm2"] - placed["alloc_mkt"]

    # ---- EXTRACT 1: Monthly x Sales Channel (72 rows) ----
    m_ch = placed.groupby(["month", "year_lbl", "sales_channel"], as_index=False).agg(
        placed_orders=("order_id", "count"),
        new_orders=("is_new_order", "sum"),
        units=("units", "sum"),
        gmv=("oi_gmv", "sum"),
        discount=("oi_disc", "sum"),
        gross_rev=("oi_gross", "sum"),
        gst=("oi_gst", "sum"),
        ret_rev_ex_gst=("refund_ex_gst", "sum"),
        rto_rev_ex_gst=("rto_rev_ex_gst", "sum"),
        cogs_gross=("oi_cogs", "sum"),
        rto_cogs_rec=("rto_cogs_rec", "sum"),
        resal_ret_cogs=("resal_ret_cogs", "sum"),
        channel_fee=("channel_fee", "sum"),
        ship_fwd=("shipping_cost", "sum"),
        ship_rev=("reverse_shipping_cost", "sum"),
        packaging=("packaging_cost", "sum"),
        pg_fee=("gateway_fee", "sum"),
        cod_orders=("cod_flag", "sum"),
        rto_orders=("rto_flag", "sum"),
        delivered_orders=("delivered_flag", "sum"),
        returned_orders=("ret_order_flag", "sum"),
    )
    sp_tbl = pool_sp.reset_index().rename(columns={"sc_alloc": "sales_channel", "pool_spend": "mkt_spend"})
    m_ch = m_ch.merge(sp_tbl, on=["month", "sales_channel"], how="left").fillna({"mkt_spend": 0.0})
    m_ch = m_ch.sort_values(["month", "sales_channel"]).reset_index(drop=True)

    # ---- EXTRACT 2: SKU-level (36 rows, 100% reconciles to placed total!) ----
    oi_p = oi[oi["order_id"].isin(set(placed["order_id"]))].copy()
    oi_p = oi_p.merge(
        placed[["order_id", "delivery_status", "oi_gross", "channel_fee", "shipping_cost",
                "reverse_shipping_cost", "packaging_cost", "gateway_fee", "alloc_mkt"]],
        on="order_id", how="left",
    )
    # Physical line returns mapped on order_item_id
    rt_line = rt_c[rt_c["order_item_id"].notna()].groupby("order_item_id", as_index=False).agg(
        l_ref_ex=("refund_ex_gst", "sum"),
        l_resal_cogs=("resal_cogs", "sum"),
        l_ret_qty=("returned_quantity", "sum"),
    )
    oi_p = oi_p.merge(rt_line, on="order_item_id", how="left").fillna({"l_ref_ex": 0.0, "l_resal_cogs": 0.0, "l_ret_qty": 0.0})
    oi_p["share"] = oi_p["gross_line_amount"] / oi_p["oi_gross"].replace(0, np.nan)
    oi_p["is_rto"] = (oi_p["delivery_status"] == "RTO").astype(int)
    oi_p["l_net_rev"] = oi_p["net_line_amount"] - oi_p["l_ref_ex"] - np.where(oi_p["is_rto"] == 1, oi_p["net_line_amount"], 0.0)
    oi_p["l_net_cogs"] = oi_p["line_cogs"] - np.where(oi_p["is_rto"] == 1, oi_p["rto_rec"], 0.0) - oi_p["l_resal_cogs"]
    oi_p["l_ch_fee"] = oi_p["share"] * oi_p["channel_fee"]
    oi_p["l_ship"] = oi_p["share"] * (oi_p["shipping_cost"] + oi_p["reverse_shipping_cost"])
    oi_p["l_pkg_pg"] = oi_p["share"] * (oi_p["packaging_cost"] + oi_p["gateway_fee"])
    oi_p["l_mkt"] = oi_p["share"] * oi_p["alloc_mkt"]

    # Add goodwill returns (order_item_id IS NULL) directly to product_id so totals tie EXACTLY!
    gw = rt_c[rt_c["order_item_id"].isna()].groupby("product_id", as_index=False).agg(
        gw_ref_ex=("refund_ex_gst", "sum"),
        gw_resal_cogs=("resal_cogs", "sum"),
    )
    sku_agg = oi_p.groupby("product_id", as_index=False).agg(
        units=("quantity", "sum"),
        gmv=("line_gmv", "sum"),
        disc=("discount_amount", "sum"),
        gross_rev=("gross_line_amount", "sum"),
        net_rev_pre_gw=("l_net_rev", "sum"),
        net_cogs_pre_gw=("l_net_cogs", "sum"),
        ch_fee=("l_ch_fee", "sum"),
        ship_tot=("l_ship", "sum"),
        pkg_pg=("l_pkg_pg", "sum"),
        alloc_mkt=("l_mkt", "sum"),
        ret_qty=("l_ret_qty", "sum"),
        del_units=("quantity", lambda s: s[oi_p.loc[s.index, "delivery_status"] == "Delivered"].sum()),
    )
    sku_agg = sku_agg.merge(gw, on="product_id", how="left").fillna({"gw_ref_ex": 0.0, "gw_resal_cogs": 0.0})
    sku_agg["net_rev"] = sku_agg["net_rev_pre_gw"] - sku_agg["gw_ref_ex"]
    sku_agg["net_cogs"] = sku_agg["net_cogs_pre_gw"] - sku_agg["gw_resal_cogs"]

    inv_sku = inv.groupby("product_id", as_index=False).agg(
        stockout_days=("stockout_days", "sum"),
        expired_units=("units_damaged_expired", "sum"),
        closing_inv_val=("inventory_value_cost", "last"),
    )
    # Defect-wave check (pump defect share of SKU returns)
    pump_ret = rt_c[rt_c["return_reason"] == "Pump / Packaging Defect"].groupby("product_id")["returned_quantity"].sum()

    sku_df = prod[["product_id", "product_name", "category", "list_price", "unit_cost", "weight_grams"]].merge(
        sku_agg[["product_id", "units", "del_units", "ret_qty", "gmv", "disc", "gross_rev", "net_rev", "net_cogs", "ch_fee", "ship_tot", "pkg_pg", "alloc_mkt"]],
        on="product_id", how="left",
    ).merge(inv_sku, on="product_id", how="left")
    sku_df["pump_defect_units"] = sku_df["product_id"].map(pump_ret).fillna(0).astype(int)
    sku_df["_sort_cm3"] = sku_df["net_rev"] - sku_df["net_cogs"] - sku_df["ch_fee"] - sku_df["ship_tot"] - sku_df["pkg_pg"] - sku_df["alloc_mkt"]
    sku_df = sku_df.sort_values("_sort_cm3", ascending=False).drop(columns=["_sort_cm3"]).reset_index(drop=True)

    # ---- EXTRACT 3: City Summary (28 clean cities, 100% reconciles!) ----
    city_df = placed.groupby(["city_clean", "shipping_city_tier"], as_index=False).agg(
        orders=("order_id", "count"),
        gmv=("oi_gmv", "sum"),
        gross_rev=("oi_gross", "sum"),
        net_rev=("realised_net_rev", "sum"),
        net_cogs=("net_cogs", "sum"),
        ch_fee=("channel_fee", "sum"),
        ship_fwd=("shipping_cost", "sum"),
        ship_rev=("reverse_shipping_cost", "sum"),
        pkg_pg=("packaging_cost", lambda s: s.sum()),
        pg_only=("gateway_fee", "sum"),
        alloc_mkt=("alloc_mkt", "sum"),
        cod_orders=("cod_flag", "sum"),
        rto_orders=("rto_flag", "sum"),
        delivered_orders=("delivered_flag", "sum"),
        returned_orders=("ret_order_flag", "sum"),
    )
    city_df["pkg_pg"] = city_df["pkg_pg"] + city_df["pg_only"]
    city_df = city_df.drop(columns=["pg_only"]).sort_values("gross_rev", ascending=False).reset_index(drop=True)

    # ---- EXTRACT 4: Acquisition Channel Summary (5 channels) ----
    comp_cnt = placed[placed["order_status"] == "Completed"].groupby("customer_id").size()
    acq_c = acq.copy()
    acq_c["comp_orders"] = acq_c["customer_id"].map(comp_cnt).fillna(0)
    acq_c["is_mature"] = (acq_c["acquisition_date"] <= "2026-05-31") & (acq_c["comp_orders"] >= 1)
    acq_c["is_rep_mature"] = ((acq_c["is_mature"]) & (acq_c["comp_orders"] >= 2)).astype(int)

    p_camp = placed.merge(camp[["campaign_id", "channel"]], on="campaign_id", how="left")
    o1_map = placed.set_index("order_id")["cm2"].to_dict()
    cust_cm2 = placed.groupby("customer_id")["cm2"].sum()

    ch_rows = []
    for ch in ["Meta", "Google", "Influencers", "Affiliates", "Organic/Direct"]:
        sub_acq = acq_c[acq_c["acquisition_channel"] == ch]
        sp = ms.loc[ms["channel"] == ch, "spend"].sum()
        plat_rev = ms.loc[ms["channel"] == ch, "platform_reported_revenue"].sum()
        db_rev = p_camp.loc[p_camp["channel"] == ch, "oi_gross"].sum() if ch != "Organic/Direct" else p_camp.loc[p_camp["channel"].isna() | (p_camp["channel"] == "Organic/Direct"), "oi_gross"].sum()
        o1_cm2 = sub_acq["first_order_id"].map(o1_map).fillna(0.0).sum()
        coh_cm2 = sub_acq["customer_id"].map(cust_cm2).fillna(0.0).sum()
        mat_n = int(sub_acq["is_mature"].sum())
        rep_n = int(sub_acq["is_rep_mature"].sum())
        ch_rows.append({
            "channel": ch,
            "new_customers": int(len(sub_acq)),
            "spend": sp,
            "platform_reported_rev": plat_rev,
            "db_attr_gross_rev": db_rev,
            "order1_cm2": o1_cm2,
            "cohort_cm2": coh_cm2,
            "mature_customers": mat_n,
            "mature_repeat_cust": rep_n,
        })
    acq_ch_df = pd.DataFrame(ch_rows)

    # ---- EXTRACT 5: Discount Band (First-Order Cohort, mature >= 180d) ----
    o1_df = placed[placed["order_id"].isin(set(acq_c.loc[acq_c["acquisition_date"] <= "2026-05-31", "first_order_id"]))].copy()
    o1_df["disc_pct"] = np.where(o1_df["oi_gmv"] > 0, o1_df["oi_disc"] / o1_df["oi_gmv"], 0.0)
    o1_df["band"] = pd.cut(o1_df["disc_pct"], [-0.01, 0.0001, 0.15, 0.2499, 1.0], labels=["Full (0%)", "Light (1–15%)", "Med (16–24%)", "Heavy (25%+)"])
    o1_df["comp_orders"] = o1_df["customer_id"].map(comp_cnt).fillna(0)
    o1_df["is_rep"] = (o1_df["comp_orders"] >= 2).astype(int)
    o1_df["cust_cm2"] = o1_df["customer_id"].map(cust_cm2).fillna(0.0)
    o1_df = o1_df.merge(acq[["customer_id", "attributed_cac"]], on="customer_id", how="left")
    o1_df["net_clv"] = o1_df["cust_cm2"] - o1_df["attributed_cac"]
    disc_df = o1_df.groupby("band", observed=False, as_index=False).agg(
        customers=("customer_id", "count"),
        avg_disc_pct=("disc_pct", "mean"),
        o1_gross_rev=("oi_gross", "sum"),
        o1_cm2=("cm2", "sum"),
        o1_net_rev=("realised_net_rev", "sum"),
        o1_del=("delivered_flag", "sum"),
        o1_ret=("ret_order_flag", "sum"),
        repeat_cust=("is_rep", "sum"),
        total_net_clv=("net_clv", "sum"),
    )
    disc_df["band"] = disc_df["band"].astype(str)

    # ---- EXTRACT 6: Customer RFM Segments (all 40,000 customers!) ----
    snap = pd.Timestamp("2026-12-01")
    comp_ord = placed[placed["order_status"] == "Completed"].copy()
    comp_ord["dt"] = pd.to_datetime(comp_ord["order_date"])
    c_rfm = comp_ord.groupby("customer_id", as_index=False).agg(
        last_dt=("dt", "max"),
        freq=("order_id", "count"),
        gross_rev=("oi_gross", "sum"),
        cm2=("cm2", "sum"),
    )
    c_rfm["recency_days"] = (snap - c_rfm["last_dt"]).dt.days
    # Bring in customers whose only order(s) were RTO/Returned so total == 40,000
    all_c = acq[["customer_id"]].merge(c_rfm, on="customer_id", how="left")
    all_c["freq"] = all_c["freq"].fillna(0).astype(int)
    all_c["gross_rev"] = all_c["gross_rev"].fillna(0.0)
    all_c["cm2"] = all_c["cm2"].fillna(0.0)
    all_c["recency_days"] = all_c["recency_days"].fillna(999).astype(int)

    def assign_seg(r):
        f, rec, cm2 = r["freq"], r["recency_days"], r["cm2"]
        if f == 0:
            return "RTO/Returned Only"
        if f >= 4 and rec <= 90:
            return "Champions"
        if f >= 2 and rec <= 90:
            return "Loyal Active"
        if f == 1 and rec <= 90:
            return "New / Single-Order (<=90d)"
        if f >= 2 and rec > 90:
            return "At-Risk Repeaters"
        return "Churned Single-Order (>90d)"

    all_c["segment"] = all_c.apply(assign_seg, axis=1)
    seg_order = ["Champions", "Loyal Active", "New / Single-Order (<=90d)", "At-Risk Repeaters", "Churned Single-Order (>90d)", "RTO/Returned Only"]
    rfm_df = all_c.groupby("segment", as_index=False).agg(
        customers=("customer_id", "count"),
        orders=("freq", "sum"),
        gross_rev=("gross_rev", "sum"),
        cm2=("cm2", "sum"),
        avg_recency=("recency_days", "mean"),
    )
    rfm_df["sort"] = rfm_df["segment"].apply(lambda s: seg_order.index(s))
    rfm_df = rfm_df.sort_values("sort").drop(columns=["sort"]).reset_index(drop=True)

    # ---- EXTRACT 7: Monthly Fixed OpEx (24 rows) ----
    opx["month"] = opx["cost_month"].str[:7]
    opx_m = opx.groupby("month", as_index=False)["amount"].sum().rename(columns={"amount": "fixed_cost"}).sort_values("month").reset_index(drop=True)

    # ---- Independent Control Totals from Raw CSVs ----
    controls = {
        "Total Placed Orders": float(len(placed)),
        "Total GMV (INR)": float(placed["oi_gmv"].sum()),
        "Total Gross Revenue (INR, order_items)": float(placed["oi_gross"].sum()),
        "Total Realised Net Revenue (INR)": float(placed["realised_net_rev"].sum()),
        "Total Net COGS (INR)": float(placed["net_cogs"].sum()),
        "Total Pre-Mktg CM2 (INR)": float(placed["cm2"].sum()),
        "Total Marketing Spend (INR)": float(ms["spend"].sum()),
        "Total Contribution Profit CM3 (INR)": float(placed["cm3"].sum()),
        "Total Fixed Operating Costs (INR)": float(opx["amount"].sum()),
        "Total Operating Profit (INR)": float(placed["cm3"].sum() - opx["amount"].sum()),
        "Total Customers": float(len(cust)),
        "Total Mature Cohort Buyers (<=May 2026)": float(len(o1_df)),
    }

    return {
        "m_ch": m_ch,
        "sku": sku_df,
        "city": city_df,
        "acq_ch": acq_ch_df,
        "disc": disc_df,
        "rfm": rfm_df,
        "opx_m": opx_m,
        "controls": controls,
        "months": sorted(m_ch["month"].unique().tolist()),
    }


# =============================================================================
# BUILD WORKBOOK (15 Sheets, 100% Live Classic Formulas)
# =============================================================================
def build_workbook(d: dict):
    wb = Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    ws_readme = wb.create_sheet("README")
    ws_raw_mc = wb.create_sheet("Raw_Monthly_Ch")
    ws_raw_sku = wb.create_sheet("Raw_SKU")
    ws_raw_seg = wb.create_sheet("Raw_Segments")
    ws_kpi = wb.create_sheet("KPI_Calc")
    ws_exec = wb.create_sheet("Executive_Summary")
    ws_rev = wb.create_sheet("Revenue_Analysis")
    ws_prod = wb.create_sheet("Product_Profitability")
    ws_cust = wb.create_sheet("Customer_Analysis")
    ws_mkt = wb.create_sheet("Marketing_Analysis")
    ws_disc = wb.create_sheet("Discount_Analysis")
    ws_geo = wb.create_sheet("Geography_Analysis")
    ws_bep = wb.create_sheet("Break_Even")
    ws_scen = wb.create_sheet("Scenario_Model")
    ws_chk = wb.create_sheet("Checks")

    # Tab colors
    ws_readme.sheet_properties.tabColor = NAVY
    ws_exec.sheet_properties.tabColor = "2A7B88"
    for w in (ws_raw_mc, ws_raw_sku, ws_raw_seg):
        w.sheet_properties.tabColor = "64748B"
    ws_chk.sheet_properties.tabColor = "15803D"
    ws_scen.sheet_properties.tabColor = "D97706"

    # -------------------------------------------------------------------------
    # SHEET 2: Raw_Monthly_Ch (72 rows Excel Table)
    # -------------------------------------------------------------------------
    mc = d["m_ch"]
    mc_cols = [
        "month", "year_lbl", "sales_channel", "placed_orders", "new_orders", "units",
        "gmv", "discount", "gross_rev", "gst", "ret_rev_ex_gst", "rto_rev_ex_gst",
        "cogs_gross", "rto_cogs_rec", "resal_ret_cogs", "channel_fee", "ship_fwd",
        "ship_rev", "packaging", "pg_fee", "cod_orders", "rto_orders",
        "delivered_orders", "returned_orders", "mkt_spend",
    ]
    add_banner(ws_raw_mc, len(mc_cols), "Raw Extract — Monthly × Sales Channel (100% Coverage)", "72 rows = 24 months × 3 channels | Deduped from data/raw/")
    style_header_row(ws_raw_mc, 4, 1, mc_cols)
    for r_idx, row in mc[mc_cols].iterrows():
        rr = 5 + r_idx
        for c_idx, col in enumerate(mc_cols, 1):
            val = row[col]
            cell = ws_raw_mc.cell(rr, c_idx, val)
            cell.font = F_BODY
            cell.border = thin_border
            if c_idx in (4, 5, 6, 21, 22, 23, 24):
                cell.number_format = FMT_INT
            elif c_idx >= 7:
                cell.number_format = FMT_INR_DEC
    mc_last = 4 + len(mc)  # 76
    add_excel_table(ws_raw_mc, f"A4:{get_column_letter(len(mc_cols))}{mc_last}", "tbl_monthly_ch")
    ws_raw_mc.freeze_panes = "D5"
    auto_width(ws_raw_mc, {1: 10, 2: 9, 3: 15, **{i: 14 for i in range(4, 26)}})

    # -------------------------------------------------------------------------
    # SHEET 3: Raw_SKU (36 rows Excel Table)
    # -------------------------------------------------------------------------
    sku = d["sku"]
    sku_cols = [
        "product_id", "product_name", "category", "list_price", "unit_cost", "weight_grams",
        "units", "del_units", "ret_qty", "gmv", "disc", "gross_rev", "net_rev", "net_cogs",
        "ch_fee", "ship_tot", "pkg_pg", "alloc_mkt", "stockout_days", "expired_units", "pump_defect_units",
    ]
    add_banner(ws_raw_sku, len(sku_cols), "Raw Extract — SKU Profitability & Inventory (36 SKUs, 100% Coverage)", "Pre-sorted by CM3 descending | Goodwill refunds & D-006 spend included")
    style_header_row(ws_raw_sku, 4, 1, sku_cols)
    for r_idx, row in sku[sku_cols].iterrows():
        rr = 5 + r_idx
        for c_idx, col in enumerate(sku_cols, 1):
            cell = ws_raw_sku.cell(rr, c_idx, row[col])
            cell.font = F_BODY
            cell.border = thin_border
            if col in ("weight_grams", "units", "del_units", "ret_qty", "stockout_days", "expired_units", "pump_defect_units"):
                cell.number_format = FMT_INT
            elif col in ("list_price", "unit_cost", "gmv", "disc", "gross_rev", "net_rev", "net_cogs", "ch_fee", "ship_tot", "pkg_pg", "alloc_mkt"):
                cell.number_format = FMT_INR_DEC
    sku_last = 4 + len(sku)  # 40
    add_excel_table(ws_raw_sku, f"A4:{get_column_letter(len(sku_cols))}{sku_last}", "tbl_sku")
    ws_raw_sku.freeze_panes = "C5"
    auto_width(ws_raw_sku, {1: 10, 2: 36, 3: 13, **{i: 13 for i in range(4, 22)}})

    # -------------------------------------------------------------------------
    # SHEET 4: Raw_Segments (City, Acq Channel, Discount, RFM, OpEx, Controls)
    # -------------------------------------------------------------------------
    add_banner(ws_raw_seg, 15, "Raw Extracts — Cities, Channels, Discounts, RFM, OpEx & Control Totals", "All Excel Tables cover 100% of the 24-month dataset")

    # Table 1: City (rows 5..33)
    city = d["city"]
    city_cols = ["city_clean", "shipping_city_tier", "orders", "gmv", "gross_rev", "net_rev", "net_cogs", "ch_fee", "ship_fwd", "ship_rev", "pkg_pg", "alloc_mkt", "cod_orders", "rto_orders", "returned_orders"]
    ws_raw_seg.cell(4, 1, "Table A: City Summary (28 clean cities)").font = F_SEC
    style_header_row(ws_raw_seg, 5, 1, city_cols)
    for r_idx, row in city[city_cols].iterrows():
        rr = 6 + r_idx
        for c_idx, col in enumerate(city_cols, 1):
            c = ws_raw_seg.cell(rr, c_idx, row[col])
            c.font = F_BODY; c.border = thin_border
            c.number_format = FMT_INT if col in ("orders", "cod_orders", "rto_orders", "returned_orders") else (FMT_INR_DEC if c_idx >= 4 else "@")
    city_last = 5 + len(city)  # 33
    add_excel_table(ws_raw_seg, f"A5:O{city_last}", "tbl_city")

    # Table 2: Acquisition Channel (rows 37..42)
    acq_ch = d["acq_ch"]
    acq_cols = ["channel", "new_customers", "spend", "platform_reported_rev", "db_attr_gross_rev", "order1_cm2", "cohort_cm2", "mature_customers", "mature_repeat_cust"]
    ws_raw_seg.cell(36, 1, "Table B: Acquisition Channel Summary (5 channels)").font = F_SEC
    style_header_row(ws_raw_seg, 37, 1, acq_cols)
    for r_idx, row in acq_ch[acq_cols].iterrows():
        rr = 38 + r_idx
        for c_idx, col in enumerate(acq_cols, 1):
            c = ws_raw_seg.cell(rr, c_idx, row[col])
            c.font = F_BODY; c.border = thin_border
            c.number_format = FMT_INT if col in ("new_customers", "mature_customers", "mature_repeat_cust") else (FMT_INR_DEC if c_idx >= 3 else "@")
    add_excel_table(ws_raw_seg, "A37:I42", "tbl_acq_ch")

    # Table 3: Discount Bands (rows 46..50)
    disc = d["disc"]
    disc_cols = ["band", "customers", "avg_disc_pct", "o1_gross_rev", "o1_cm2", "o1_net_rev", "o1_del", "o1_ret", "repeat_cust", "total_net_clv"]
    ws_raw_seg.cell(45, 1, "Table C: First-Order Discount Bands (Mature >=180d cohorts)").font = F_SEC
    style_header_row(ws_raw_seg, 46, 1, disc_cols)
    for r_idx, row in disc[disc_cols].iterrows():
        rr = 47 + r_idx
        for c_idx, col in enumerate(disc_cols, 1):
            c = ws_raw_seg.cell(rr, c_idx, row[col])
            c.font = F_BODY; c.border = thin_border
            if col in ("customers", "o1_del", "o1_ret", "repeat_cust"):
                c.number_format = FMT_INT
            elif col == "avg_disc_pct":
                c.number_format = FMT_PCT
            elif c_idx >= 4:
                c.number_format = FMT_INR_DEC
    add_excel_table(ws_raw_seg, "A46:J50", "tbl_disc")

    # Table 4: RFM Segments (rows 54..60)
    rfm = d["rfm"]
    rfm_cols = ["segment", "customers", "orders", "gross_rev", "cm2", "avg_recency"]
    ws_raw_seg.cell(53, 1, "Table D: Customer RFM Segments (40,000 customers, snapshot 2026-12-01)").font = F_SEC
    style_header_row(ws_raw_seg, 54, 1, rfm_cols)
    for r_idx, row in rfm[rfm_cols].iterrows():
        rr = 55 + r_idx
        for c_idx, col in enumerate(rfm_cols, 1):
            c = ws_raw_seg.cell(rr, c_idx, row[col])
            c.font = F_BODY; c.border = thin_border
            c.number_format = FMT_INT if col in ("customers", "orders") else ("0.0" if col == "avg_recency" else (FMT_INR_DEC if c_idx >= 4 else "@"))
    add_excel_table(ws_raw_seg, "A54:F60", "tbl_rfm")

    # Table 5: Monthly OpEx (rows 64..88)
    opx_m = d["opx_m"]
    ws_raw_seg.cell(63, 1, "Table E: Monthly Fixed Operating Costs (24 months)").font = F_SEC
    style_header_row(ws_raw_seg, 64, 1, ["month", "fixed_cost"])
    for r_idx, row in opx_m.iterrows():
        rr = 65 + r_idx
        ws_raw_seg.cell(rr, 1, row["month"]).border = thin_border
        c = ws_raw_seg.cell(rr, 2, row["fixed_cost"])
        c.number_format = FMT_INR_DEC; c.border = thin_border
    add_excel_table(ws_raw_seg, "A64:B88", "tbl_opex")

    # Table 6: Control Totals from data/raw (side by side at K64:L76)
    ws_raw_seg.cell(63, 11, "Table F: Independent data/raw Control Totals").font = F_SEC
    style_header_row(ws_raw_seg, 64, 11, ["metric", "raw_value"])
    ctrl_items = list(d["controls"].items())
    for i, (k, v) in enumerate(ctrl_items):
        rr = 65 + i
        ck = ws_raw_seg.cell(rr, 11, k); ck.font = F_BODY; ck.border = thin_border
        cv = ws_raw_seg.cell(rr, 12, v); cv.font = F_BODY; cv.border = thin_border
        cv.number_format = FMT_INT if "Orders" in k or "Customers" in k or "Buyers" in k else FMT_INR_DEC
    add_excel_table(ws_raw_seg, f"K64:L{64 + len(ctrl_items)}", "tbl_controls")
    auto_width(ws_raw_seg, {1: 28, 2: 14, 3: 13, 4: 16, 5: 16, 6: 14, 7: 14, 8: 13, 9: 13, 10: 14, 11: 36, 12: 18, 13: 11, 14: 11, 15: 13})

    # -------------------------------------------------------------------------
    # SHEET 5: KPI_Calc (72 live-formula rows + Total row 77)
    # -------------------------------------------------------------------------
    kpi_hdrs = [
        "Month", "Year", "Channel", "Orders", "GMV", "Discount", "Disc %",
        "Gross Rev", "GST", "Ret/RTO Rev", "Net Rev", "Net COGS", "Gross Profit",
        "GM %", "Ch Fee", "Ship (Fwd+Rev)", "Pkg+PG", "CM2", "CM2 %",
        "Mkt Spend", "CM3", "CM3 %", "Fixed (Alloc)", "Op Profit", "AOV", "RTO %", "Ret %",
    ]
    add_banner(ws_kpi, len(kpi_hdrs), "KPI Calculation Engine (Month × Channel — 100% Live Formulas)", "Every line follows docs/02_kpi_definitions.md | Fixed cost allocated pro-rata by monthly Net Rev")
    style_header_row(ws_kpi, 4, 1, kpi_hdrs)
    for idx in range(len(mc)):
        r = 5 + idx
        fill = FILL_ZEBRA if idx % 2 else None
        ws_kpi.cell(r, 1, f"=Raw_Monthly_Ch!A{r}").font = F_LINK
        ws_kpi.cell(r, 2, f"=Raw_Monthly_Ch!B{r}").font = F_LINK
        ws_kpi.cell(r, 3, f"=Raw_Monthly_Ch!C{r}").font = F_LINK
        ws_kpi.cell(r, 4, f"=Raw_Monthly_Ch!D{r}").font = F_LINK
        ws_kpi.cell(r, 5, f"=Raw_Monthly_Ch!G{r}").font = F_LINK
        ws_kpi.cell(r, 6, f"=Raw_Monthly_Ch!H{r}").font = F_LINK
        ws_kpi.cell(r, 7, f"=IFERROR(F{r}/E{r},0)").font = F_BODY
        ws_kpi.cell(r, 8, f"=Raw_Monthly_Ch!I{r}").font = F_LINK
        ws_kpi.cell(r, 9, f"=Raw_Monthly_Ch!J{r}").font = F_LINK
        ws_kpi.cell(r, 10, f"=Raw_Monthly_Ch!K{r}+Raw_Monthly_Ch!L{r}").font = F_LINK
        ws_kpi.cell(r, 11, f"=(H{r}-I{r})-J{r}").font = F_BODY
        ws_kpi.cell(r, 12, f"=Raw_Monthly_Ch!M{r}-Raw_Monthly_Ch!N{r}-Raw_Monthly_Ch!O{r}").font = F_LINK
        ws_kpi.cell(r, 13, f"=K{r}-L{r}").font = F_BODY
        ws_kpi.cell(r, 14, f"=IFERROR(M{r}/K{r},0)").font = F_BODY
        ws_kpi.cell(r, 15, f"=Raw_Monthly_Ch!P{r}").font = F_LINK
        ws_kpi.cell(r, 16, f"=Raw_Monthly_Ch!Q{r}+Raw_Monthly_Ch!R{r}").font = F_LINK
        ws_kpi.cell(r, 17, f"=Raw_Monthly_Ch!S{r}+Raw_Monthly_Ch!T{r}").font = F_LINK
        ws_kpi.cell(r, 18, f"=M{r}-O{r}-P{r}-Q{r}").font = F_BODY
        ws_kpi.cell(r, 19, f"=IFERROR(R{r}/K{r},0)").font = F_BODY
        ws_kpi.cell(r, 20, f"=Raw_Monthly_Ch!Y{r}").font = F_LINK
        ws_kpi.cell(r, 21, f"=R{r}-T{r}").font = F_BOLD
        ws_kpi.cell(r, 22, f"=IFERROR(U{r}/K{r},0)").font = F_BODY
        ws_kpi.cell(r, 23, f"=IFERROR(INDEX(Raw_Segments!$B$65:$B$88,MATCH(A{r},Raw_Segments!$A$65:$A$88,0))*(K{r}/SUMIF($A$5:$A$76,A{r},$K$5:$K$76)),0)").font = F_BODY
        ws_kpi.cell(r, 24, f"=U{r}-W{r}").font = F_BODY
        ws_kpi.cell(r, 25, f"=IFERROR(H{r}/D{r},0)").font = F_BODY
        ws_kpi.cell(r, 26, f"=IFERROR(Raw_Monthly_Ch!V{r}/D{r},0)").font = F_BODY
        ws_kpi.cell(r, 27, f"=IFERROR(Raw_Monthly_Ch!X{r}/Raw_Monthly_Ch!W{r},0)").font = F_BODY
        for c_i in range(1, 28):
            cell = ws_kpi.cell(r, c_i)
            cell.border = thin_border
            if fill: cell.fill = fill
            if c_i == 4: cell.number_format = FMT_INT
            elif c_i in (7, 14, 19, 22, 26, 27): cell.number_format = FMT_PCT
            elif c_i in (5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 20, 21, 23, 24, 25): cell.number_format = FMT_INR

    # Total row 77
    tr = 77
    ws_kpi.cell(tr, 1, "TOTAL").font = F_BOLD
    ws_kpi.cell(tr, 2, "24m").font = F_BOLD
    ws_kpi.cell(tr, 3, "All Channels").font = F_BOLD
    for c_i in (4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 20, 21, 23, 24):
        colL = get_column_letter(c_i)
        ws_kpi.cell(tr, c_i, f"=SUM({colL}5:{colL}76)").font = F_BOLD
    ws_kpi.cell(tr, 7, "=IFERROR(F77/E77,0)").font = F_BOLD
    ws_kpi.cell(tr, 14, "=IFERROR(M77/K77,0)").font = F_BOLD
    ws_kpi.cell(tr, 19, "=IFERROR(R77/K77,0)").font = F_BOLD
    ws_kpi.cell(tr, 22, "=IFERROR(U77/K77,0)").font = F_BOLD
    ws_kpi.cell(tr, 25, "=IFERROR(H77/D77,0)").font = F_BOLD
    ws_kpi.cell(tr, 26, "=IFERROR(SUM(Raw_Monthly_Ch!V5:V76)/D77,0)").font = F_BOLD
    ws_kpi.cell(tr, 27, "=IFERROR(SUM(Raw_Monthly_Ch!X5:X76)/SUM(Raw_Monthly_Ch!W5:W76),0)").font = F_BOLD
    for c_i in range(1, 28):
        c = ws_kpi.cell(tr, c_i); c.fill = FILL_LIGHT; c.border = total_border
        if c_i == 4: c.number_format = FMT_INT
        elif c_i in (7, 14, 19, 22, 26, 27): c.number_format = FMT_PCT
        elif c_i >= 5: c.number_format = FMT_INR
    ws_kpi.freeze_panes = "D5"
    auto_width(ws_kpi, {1: 10, 2: 7, 3: 15, 4: 9, **{i: 12.5 for i in range(5, 28)}})

    # -------------------------------------------------------------------------
    # SHEET 6: Executive_Summary
    # -------------------------------------------------------------------------
    add_banner(ws_exec, 10, "Executive Summary — Velora Beauty Profitability Dashboard", "Headline verdict, Year 1 vs Year 2 P&L bridge & channel contribution")

    # KPI Cards (rows 4–5)
    cards = [
        (1, 2, "NET REVENUE (24M)", "=KPI_Calc!K77", FMT_INR),
        (3, 4, "GROSS MARGIN %", "=KPI_Calc!N77", FMT_PCT),
        (5, 6, "CONTRIB. PROFIT (CM3)", "=KPI_Calc!U77", FMT_INR),
        (7, 8, "CM3 MARGIN %", "=KPI_Calc!V77", FMT_PCT),
        (9, 10, "OPERATING PROFIT (24M)", "=KPI_Calc!X77", FMT_INR),
    ]
    ws_exec.row_dimensions[4].height = 17
    ws_exec.row_dimensions[5].height = 28
    for c1, c2, lbl, fml, nf in cards:
        ws_exec.merge_cells(start_row=4, start_column=c1, end_row=4, end_column=c2)
        ws_exec.merge_cells(start_row=5, start_column=c1, end_row=5, end_column=c2)
        cl = ws_exec.cell(4, c1, lbl); cl.font = F_KPI_LBL; cl.fill = FILL_LIGHT; cl.alignment = Alignment(horizontal="center", vertical="center")
        cv = ws_exec.cell(5, c1, fml); cv.font = F_KPI_VAL; cv.fill = FILL_LIGHT; cv.number_format = nf; cv.alignment = Alignment(horizontal="center", vertical="center")
        for rr in (4, 5):
            for cc in (c1, c2):
                ws_exec.cell(rr, cc).border = thin_border

    # Verdict Box (rows 7–8)
    ws_exec.merge_cells("A7:B8")
    vl = ws_exec.cell(7, 1, "VERDICT:\nProfitable or Just Growing?")
    vl.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF"); vl.fill = FILL_NAVY
    vl.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws_exec.merge_cells("C7:J8")
    vc = ws_exec.cell(7, 3, '=IF(AND(D14>0,D20<0,E23<0),"JUST GROWING (NOT PROFITABLY) — Revenue grew +"&TEXT(E14,"0.0%")&" YoY, but CM3 ₹ fell "&TEXT(E20,"0.0%")&" and Operating Profit flipped from +"&TEXT(C23/100000,"₹0.0")&"L (Y1) to "&TEXT(D23/100000,"₹0.0")&"L (Y2).",IF(D23>0,"PROFITABLE GROWTH","MIXED — Review margin drivers"))')
    vc.font = Font(name="Calibri", size=10, bold=True, color="7F1D1D"); vc.fill = FILL_RED
    vc.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    for rr in (7, 8):
        for cc in range(1, 11):
            ws_exec.cell(rr, cc).border = thin_border

    # Year 1 vs Year 2 P&L Bridge Table (rows 10..24)
    ws_exec.cell(10, 1, "P&L Summary: Year 1 (Dec24–Nov25) vs Year 2 (Dec25–Nov26)").font = F_SEC
    style_header_row(ws_exec, 11, 1, ["Metric", "Total 24m", "Year 1", "Year 2", "YoY Change", "% of Net Rev (Y1)", "% of Net Rev (Y2)", "Status / Note"])
    ws_exec.merge_cells("H11:J11")
    pnl_specs = [
        ("Placed Orders", "D", FMT_INT, "Volume growth", False),
        ("GMV (MRP, incl. GST)", "E", FMT_INR, "Catalog demand", False),
        ("Gross Revenue (incl. GST)", "H", FMT_INR, "Billed top line", False),
        ("Discounts Given", "F", FMT_INR, "Discount creep!", False),
        ("Realised Net Revenue (ex-GST)", "K", FMT_INR, "Base for margins", True),
        ("Net COGS (after RTO recovery)", "L", FMT_INR, "85% RTO recovered", False),
        ("Gross Profit", "M", FMT_INR, "Looks healthy (~67%)", True),
        ("Channel Fees (Mktpl + Q-Comm)", "O", FMT_INR, "Q-Comm 28% shift", False),
        ("Shipping (Fwd + Rev)", "P", FMT_INR, "Tier-2 COD/RTO drag", False),
        ("Packaging + PG/COD Fees", "Q", FMT_INR, "Per-order variable", False),
        ("Pre-Mktg Contribution (CM2)", "R", FMT_INR, "Before ad spend", True),
        ("Marketing Spend", "T", FMT_INR, "Meta CAC surged", False),
        ("Contribution Profit (CM3)", "U", FMT_INR, "DECLINED YoY!", True),
        ("Fixed Operating Costs", "W", FMT_INR, "Step-up in Y2", False),
        ("Operating Profit (EBITDA proxy)", "X", FMT_INR, "Flipped to LOSS", True),
    ]
    # Placeholders carefully aligned to row refs used in Verdict formula!
    # Check Verdict formula refs: D14=Y2 GrossRev, E14=YoY GrossRev, D20=?, let's overwrite Verdict cleanly AFTER row numbers fixed!
    r_map = {}
    for i, (lbl, colL, nf, note, is_tot) in enumerate(pnl_specs):
        rr = 12 + i
        r_map[colL] = rr
        ws_exec.cell(rr, 1, lbl).font = F_BOLD if is_tot else F_BODY
        ws_exec.cell(rr, 2, f"=KPI_Calc!{colL}77").number_format = nf
        ws_exec.cell(rr, 3, f'=SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!${colL}$5:${colL}$76)').number_format = nf
        ws_exec.cell(rr, 4, f'=SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!${colL}$5:${colL}$76)').number_format = nf
        if colL == "X":
            ws_exec.cell(rr, 5, "=D{0}-C{0}".format(rr)).number_format = FMT_INR
        else:
            ws_exec.cell(rr, 5, f"=IFERROR((D{rr}-C{rr})/ABS(C{rr}),0)").number_format = FMT_PCT
        if colL == "D":
            ws_exec.cell(rr, 6, ""); ws_exec.cell(rr, 7, "")
        else:
            ws_exec.cell(rr, 6, f"=IFERROR(C{rr}/C$16,0)").number_format = FMT_PCT
            ws_exec.cell(rr, 7, f"=IFERROR(D{rr}/D$16,0)").number_format = FMT_PCT
        ws_exec.merge_cells(start_row=rr, start_column=8, end_row=rr, end_column=10)
        ws_exec.cell(rr, 8, note).font = F_NOTE
        for cc in range(1, 11):
            cell = ws_exec.cell(rr, cc)
            cell.border = total_border if is_tot else thin_border
            if is_tot:
                cell.fill = FILL_LIGHT; cell.font = F_BOLD
            elif cc in (2, 3, 4):
                cell.font = F_LINK
    # Fix exact row references in Verdict formula!
    vc.value = (
        f'=IF(AND(D{r_map["H"]}>C{r_map["H"]},D{r_map["U"]}<C{r_map["U"]},D{r_map["X"]}<0),'
        f'"JUST GROWING — NOT PROFITABLY: Gross Rev grew "&TEXT(E{r_map["H"]},"+0.0%")&" YoY, "'
        f'&"but CM3 ₹ fell "&TEXT(E{r_map["U"]},"0.0%")&" ("&TEXT(F{r_map["U"]},"0.0%")&" → "&TEXT(G{r_map["U"]},"0.0%")&" of Net Rev) "'
        f'&"and Operating Profit flipped from "&TEXT(C{r_map["X"]}/100000,"+₹0.0")&"L (Y1) to "&TEXT(D{r_map["X"]}/100000,"₹0.0")&"L (Y2).",'
        f'"CHECK PROFITABILITY METRICS")'
    )

    # Channel Summary Table (rows 29..33)
    ws_exec.cell(28, 1, "Sales Channel Economics (24 Months Combined)").font = F_SEC
    style_header_row(ws_exec, 29, 1, ["Sales Channel", "Orders", "Gross Rev", "Net Rev", "GM %", "Ch Fee %", "CM2", "Mkt Spend", "CM3", "CM3 %"])
    for i, ch in enumerate(["Website", "Marketplace", "Quick-Commerce"]):
        rr = 30 + i
        ws_exec.cell(rr, 1, ch).font = F_BOLD
        ws_exec.cell(rr, 2, f'=SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$D$5:$D$76)').number_format = FMT_INT
        ws_exec.cell(rr, 3, f'=SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$H$5:$H$76)').number_format = FMT_INR
        ws_exec.cell(rr, 4, f'=SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$K$5:$K$76)').number_format = FMT_INR
        ws_exec.cell(rr, 5, f'=IFERROR(SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$M$5:$M$76)/D{rr},0)').number_format = FMT_PCT
        ws_exec.cell(rr, 6, f'=IFERROR(SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$O$5:$O$76)/C{rr},0)').number_format = FMT_PCT
        ws_exec.cell(rr, 7, f'=SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$R$5:$R$76)').number_format = FMT_INR
        ws_exec.cell(rr, 8, f'=SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$T$5:$T$76)').number_format = FMT_INR
        ws_exec.cell(rr, 9, f'=SUMIF(KPI_Calc!$C$5:$C$76,A{rr},KPI_Calc!$U$5:$U$76)').number_format = FMT_INR
        ws_exec.cell(rr, 10, f'=IFERROR(I{rr}/D{rr},0)').number_format = FMT_PCT
        for cc in range(1, 11):
            ws_exec.cell(rr, cc).border = thin_border
    ws_exec.cell(33, 1, "Total").font = F_BOLD
    for cc in (2, 3, 4, 7, 8, 9):
        colL = get_column_letter(cc)
        ws_exec.cell(33, cc, f"=SUM({colL}30:{colL}32)").number_format = FMT_INT if cc == 2 else FMT_INR
    ws_exec.cell(33, 5, "=IFERROR(KPI_Calc!M77/D33,0)").number_format = FMT_PCT
    ws_exec.cell(33, 6, "=IFERROR(KPI_Calc!O77/C33,0)").number_format = FMT_PCT
    ws_exec.cell(33, 10, "=IFERROR(I33/D33,0)").number_format = FMT_PCT
    for cc in range(1, 11):
        c = ws_exec.cell(33, cc); c.fill = FILL_LIGHT; c.border = total_border; c.font = F_BOLD

    # Chart on Executive Summary: Year 1 vs Year 2 Net Rev, CM2, CM3
    ch_exec = BarChart()
    ch_exec.type = "col"
    ch_exec.grouping = "clustered"
    ch_exec.title = "Channel Net Revenue vs CM3 (₹)"
    ch_exec.y_axis.number_format = '₹#,##0,,"Cr"'
    data_ref = Reference(ws_exec, min_col=4, max_col=4, min_row=29, max_row=32)
    data_cm3 = Reference(ws_exec, min_col=9, max_col=9, min_row=29, max_row=32)
    cats = Reference(ws_exec, min_col=1, min_row=30, max_row=32)
    ch_exec.add_data(data_ref, titles_from_data=True)
    ch_exec.add_data(data_cm3, titles_from_data=True)
    ch_exec.set_categories(cats)
    ch_exec.series[0].graphicalProperties.solidFill = "4C78A8"
    ch_exec.series[1].graphicalProperties.solidFill = "F58518"
    ch_exec.width = 18; ch_exec.height = 9
    ws_exec.add_chart(ch_exec, "A35")
    auto_width(ws_exec, {1: 29, 2: 14, 3: 14, 4: 14, 5: 13, 6: 13, 7: 13, 8: 13, 9: 13, 10: 11})

    # -------------------------------------------------------------------------
    # SHEET 7: Revenue_Analysis (24 months + Volume vs AOV Decomposition)
    # -------------------------------------------------------------------------
    add_banner(ws_rev, 13, "Revenue Analysis — Monthly Trend & Growth Driver Decomposition", "Splits Gross Revenue Δ into Order Volume Effect vs AOV Effect (MoM & YoY)")
    rev_hdrs = ["Month", "Year", "Orders", "Gross AOV", "Avg Disc %", "GMV", "Gross Rev", "Net Rev", "CM3", "Op Profit", "MoM Net %", "YoY Net %", "CM3 %"]
    style_header_row(ws_rev, 4, 1, rev_hdrs)
    for i, m in enumerate(d["months"]):
        r = 5 + i
        yr = "Year 1" if i < 12 else "Year 2"
        ws_rev.cell(r, 1, m)
        ws_rev.cell(r, 2, yr)
        ws_rev.cell(r, 3, f'=SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$D$5:$D$76)').number_format = FMT_INT
        ws_rev.cell(r, 4, f"=IFERROR(G{r}/C{r},0)").number_format = FMT_INR
        ws_rev.cell(r, 5, f'=IFERROR(SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$F$5:$F$76)/F{r},0)').number_format = FMT_PCT
        ws_rev.cell(r, 6, f'=SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$E$5:$E$76)').number_format = FMT_INR
        ws_rev.cell(r, 7, f'=SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$H$5:$H$76)').number_format = FMT_INR
        ws_rev.cell(r, 8, f'=SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$K$5:$K$76)').number_format = FMT_INR
        ws_rev.cell(r, 9, f'=SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$U$5:$U$76)').number_format = FMT_INR
        ws_rev.cell(r, 10, f'=SUMIF(KPI_Calc!$A$5:$A$76,A{r},KPI_Calc!$X$5:$X$76)').number_format = FMT_INR
        ws_rev.cell(r, 11, "-" if i == 0 else f"=IFERROR((H{r}-H{r-1})/H{r-1},0)").number_format = FMT_PCT
        ws_rev.cell(r, 12, "-" if i < 12 else f"=IFERROR((H{r}-H{r-12})/H{r-12},0)").number_format = FMT_PCT
        ws_rev.cell(r, 13, f"=IFERROR(I{r}/H{r},0)").number_format = FMT_PCT
        for cc in range(1, 14):
            cell = ws_rev.cell(r, cc); cell.border = thin_border
            if i % 2: cell.fill = FILL_ZEBRA

    # YoY Volume vs AOV Decomposition Block (rows 31..37)
    ws_rev.cell(30, 1, "YoY Gross Revenue Driver Decomposition (Year 1 → Year 2)").font = F_SEC
    style_header_row(ws_rev, 31, 1, ["Driver", "Year 1", "Year 2", "Δ (Abs / %)", "₹ Revenue Impact", "Share of Δ Rev"])
    ws_rev.cell(32, 1, "Placed Orders").font = F_BODY
    ws_rev.cell(32, 2, '=SUMIF(B5:B28,"Year 1",C5:C28)').number_format = FMT_INT
    ws_rev.cell(32, 3, '=SUMIF(B5:B28,"Year 2",C5:C28)').number_format = FMT_INT
    ws_rev.cell(32, 4, "=IFERROR((C32-B32)/B32,0)").number_format = FMT_PCT
    ws_rev.cell(32, 5, "=(C32-B32)*B33").number_format = FMT_INR
    ws_rev.cell(32, 6, "=IFERROR(E32/(C34-B34),0)").number_format = FMT_PCT

    ws_rev.cell(33, 1, "Gross AOV (₹)").font = F_BODY
    ws_rev.cell(33, 2, "=IFERROR(B34/B32,0)").number_format = FMT_INR_DEC
    ws_rev.cell(33, 3, "=IFERROR(C34/C32,0)").number_format = FMT_INR_DEC
    ws_rev.cell(33, 4, "=IFERROR((C33-B33)/B33,0)").number_format = FMT_PCT
    ws_rev.cell(33, 5, "=C32*(C33-B33)").number_format = FMT_INR
    ws_rev.cell(33, 6, "=IFERROR(E33/(C34-B34),0)").number_format = FMT_PCT

    ws_rev.cell(34, 1, "Total Gross Revenue (Incl. GST)").font = F_BOLD
    ws_rev.cell(34, 2, '=SUMIF(B5:B28,"Year 1",G5:G28)').number_format = FMT_INR
    ws_rev.cell(34, 3, '=SUMIF(B5:B28,"Year 2",G5:G28)').number_format = FMT_INR
    ws_rev.cell(34, 4, "=IFERROR((C34-B34)/B34,0)").number_format = FMT_PCT
    ws_rev.cell(34, 5, "=C34-B34").number_format = FMT_INR
    ws_rev.cell(34, 6, "=IFERROR((E32+E33)/E34,0)").number_format = FMT_PCT

    ws_rev.cell(35, 1, "Avg Discount % (Price/Promo drag)").font = F_BODY
    ws_rev.cell(35, 2, '=IFERROR(SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$F$5:$F$76)/SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$E$5:$E$76),0)').number_format = FMT_PCT
    ws_rev.cell(35, 3, '=IFERROR(SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$F$5:$F$76)/SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$E$5:$E$76),0)').number_format = FMT_PCT
    ws_rev.cell(35, 4, "=C35-B35").number_format = '+0.0%;-0.0%'
    ws_rev.cell(35, 5, '=-SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$E$5:$E$76)*(C35-B35)').number_format = FMT_INR
    ws_rev.cell(35, 6, "=IFERROR(E35/E34,0)").number_format = FMT_PCT
    for rr in range(32, 36):
        for cc in range(1, 7):
            c = ws_rev.cell(rr, cc); c.border = total_border if rr == 34 else thin_border
            if rr == 34: c.fill = FILL_LIGHT; c.font = F_BOLD

    # Chart: Monthly Net Rev vs CM3 vs Op Profit
    lc = LineChart()
    lc.title = "Monthly Net Revenue, CM3 & Operating Profit (₹)"
    lc.add_data(Reference(ws_rev, min_col=8, max_col=10, min_row=4, max_row=28), titles_from_data=True)
    lc.set_categories(Reference(ws_rev, min_col=1, min_row=5, max_row=28))
    lc.series[0].graphicalProperties.line.solidFill = "4C78A8"
    lc.series[1].graphicalProperties.line.solidFill = "F58518"
    lc.series[2].graphicalProperties.line.solidFill = "E45756"
    lc.width = 21; lc.height = 10
    ws_rev.add_chart(lc, "A37")
    auto_width(ws_rev, {1: 11, 2: 8, 3: 10, 4: 11, 5: 11, **{i: 14 for i in range(6, 14)}})

    # -------------------------------------------------------------------------
    # SHEET 8: Product_Profitability (36 SKUs + Pareto 80/20 + Action Flags)
    # -------------------------------------------------------------------------
    p_hdrs = [
        "SKU ID", "Product Name", "Category", "Units", "Avg Disc %", "Net Rev",
        "Net COGS", "GM %", "CM2", "Alloc Mkt", "CM3", "CM3 %",
        "Rank", "Cum CM3 ₹", "Cum CM3 %", "80/20?", "Ret Rate %", "Stockouts(d)", "Expired", "Action Flag",
    ]
    add_banner(ws_prod, len(p_hdrs), "Product Profitability — SKU Ranking, Pareto (80/20) & Action Flags", "All 36 SKUs reconciled 100% to KPI_Calc | Action rules driven by live nested IF")
    style_header_row(ws_prod, 4, 1, p_hdrs)
    for i in range(len(sku)):
        r = 5 + i
        ws_prod.cell(r, 1, f"=Raw_SKU!A{r}").font = F_LINK
        ws_prod.cell(r, 2, f"=Raw_SKU!B{r}").font = F_LINK
        ws_prod.cell(r, 3, f"=Raw_SKU!C{r}").font = F_LINK
        ws_prod.cell(r, 4, f"=Raw_SKU!G{r}").number_format = FMT_INT
        ws_prod.cell(r, 5, f"=IFERROR(Raw_SKU!K{r}/Raw_SKU!J{r},0)").number_format = FMT_PCT
        ws_prod.cell(r, 6, f"=Raw_SKU!M{r}").number_format = FMT_INR
        ws_prod.cell(r, 7, f"=Raw_SKU!N{r}").number_format = FMT_INR
        ws_prod.cell(r, 8, f"=IFERROR((F{r}-G{r})/F{r},0)").number_format = FMT_PCT
        ws_prod.cell(r, 9, f"=F{r}-G{r}-Raw_SKU!O{r}-Raw_SKU!P{r}-Raw_SKU!Q{r}").number_format = FMT_INR
        ws_prod.cell(r, 10, f"=Raw_SKU!R{r}").number_format = FMT_INR
        ws_prod.cell(r, 11, f"=I{r}-J{r}").number_format = FMT_INR
        ws_prod.cell(r, 12, f"=IFERROR(K{r}/F{r},0)").number_format = FMT_PCT
        ws_prod.cell(r, 13, f"=RANK(K{r},$K$5:$K$40)").number_format = FMT_INT
        ws_prod.cell(r, 14, f"=SUM($K$5:K{r})").number_format = FMT_INR
        ws_prod.cell(r, 15, f"=IFERROR(N{r}/$K$41,0)").number_format = FMT_PCT
        ws_prod.cell(r, 16, f'=IF(O{r}<=0.8,"Top 80%","Tail")')
        ws_prod.cell(r, 17, f"=IFERROR(Raw_SKU!I{r}/Raw_SKU!H{r},0)").number_format = FMT_PCT
        ws_prod.cell(r, 18, f"=Raw_SKU!S{r}").number_format = FMT_INT
        ws_prod.cell(r, 19, f"=Raw_SKU!T{r}").number_format = FMT_INT
        ws_prod.cell(r, 20, f'=IF(K{r}<0,"Reprice / Cap Promo",IF(IFERROR(Raw_SKU!U{r}/Raw_SKU!H{r},0)>=0.012,"Fix Defect",IF(AND(D{r}<1000,S{r}>=100),"Discontinue",IF(AND(R{r}>=10,K{r}>=800000),"Promote + Fix Stockout",IF(AND(O{r}<=0.7,L{r}>=0.2),"Promote / Scale","Maintain")))))')
        for cc in range(1, 21):
            cell = ws_prod.cell(r, cc); cell.border = thin_border
            if i % 2: cell.fill = FILL_ZEBRA
    # Total row 41
    ws_prod.cell(41, 1, "TOTAL").font = F_BOLD
    ws_prod.cell(41, 2, "36 SKUs").font = F_BOLD
    for cc in (4, 6, 7, 9, 10, 11, 18, 19):
        colL = get_column_letter(cc)
        ws_prod.cell(41, cc, f"=SUM({colL}5:{colL}40)").number_format = FMT_INT if cc in (4, 18, 19) else FMT_INR
    ws_prod.cell(41, 5, "=IFERROR(SUM(Raw_SKU!K5:K40)/SUM(Raw_SKU!J5:J40),0)").number_format = FMT_PCT
    ws_prod.cell(41, 8, "=IFERROR((F41-G41)/F41,0)").number_format = FMT_PCT
    ws_prod.cell(41, 12, "=IFERROR(K41/F41,0)").number_format = FMT_PCT
    ws_prod.cell(41, 17, "=IFERROR(SUM(Raw_SKU!I5:I40)/SUM(Raw_SKU!H5:H40),0)").number_format = FMT_PCT
    for cc in range(1, 21):
        c = ws_prod.cell(41, cc); c.fill = FILL_LIGHT; c.border = total_border; c.font = F_BOLD
    ws_prod.conditional_formatting.add("K5:K40", CellIsRule(operator="lessThan", formula=["0"], fill=FILL_RED))
    ws_prod.conditional_formatting.add("L5:L40", CellIsRule(operator="greaterThanOrEqual", formula=["0.25"], fill=FILL_GREEN))

    # Pareto Bar + Line Chart (Top 15 + Bottom 5? Plot all 36!)
    p_bar = BarChart()
    p_bar.title = "SKU Contribution Profit CM3 (₹) & Cumulative Pareto %"
    p_bar.add_data(Reference(ws_prod, min_col=11, max_col=11, min_row=4, max_row=40), titles_from_data=True)
    p_bar.set_categories(Reference(ws_prod, min_col=1, min_row=5, max_row=40))
    p_bar.series[0].graphicalProperties.solidFill = "4C78A8"
    p_line = LineChart()
    p_line.add_data(Reference(ws_prod, min_col=15, max_col=15, min_row=4, max_row=40), titles_from_data=True)
    p_line.y_axis.axId = 200
    p_line.y_axis.number_format = "0%"
    p_line.series[0].graphicalProperties.line.solidFill = "E45756"
    p_bar.y_axis.crosses = "min"
    p_bar += p_line
    p_bar.width = 24; p_bar.height = 10
    ws_prod.add_chart(p_bar, "A43")
    ws_prod.freeze_panes = "C5"
    auto_width(ws_prod, {1: 9, 2: 34, 3: 12, 4: 8, 5: 10, 6: 12, 7: 12, 8: 8, 9: 12, 10: 12, 11: 12, 12: 8, 13: 6, 14: 13, 15: 10, 16: 9, 17: 9, 18: 10, 19: 8, 20: 21})

    # -------------------------------------------------------------------------
    # SHEET 9: Customer_Analysis (New vs Returning + RFM Segments)
    # -------------------------------------------------------------------------
    add_banner(ws_cust, 8, "Customer Analysis — New vs Returning Mix & RFM Segmentation", "All 40,000 customers included | Snapshot date: 2026-12-01 | 90-day churn threshold (D-008)")
    ws_cust.cell(4, 1, "New vs Returning Orders (24 Months)").font = F_SEC
    style_header_row(ws_cust, 5, 1, ["Period", "Total Orders", "New Orders", "Returning Orders", "New %", "Returning %"])
    for i, lbl in enumerate(["Year 1", "Year 2", "Total 24m"]):
        rr = 6 + i
        ws_cust.cell(rr, 1, lbl).font = F_BOLD if i == 2 else F_BODY
        if i < 2:
            ws_cust.cell(rr, 2, f'=SUMIF(Raw_Monthly_Ch!$B$5:$B$76,"{lbl}",Raw_Monthly_Ch!$D$5:$D$76)').number_format = FMT_INT
            ws_cust.cell(rr, 3, f'=SUMIF(Raw_Monthly_Ch!$B$5:$B$76,"{lbl}",Raw_Monthly_Ch!$E$5:$E$76)').number_format = FMT_INT
        else:
            ws_cust.cell(rr, 2, "=SUM(B6:B7)").number_format = FMT_INT
            ws_cust.cell(rr, 3, "=SUM(C6:C7)").number_format = FMT_INT
        ws_cust.cell(rr, 4, f"=B{rr}-C{rr}").number_format = FMT_INT
        ws_cust.cell(rr, 5, f"=IFERROR(C{rr}/B{rr},0)").number_format = FMT_PCT
        ws_cust.cell(rr, 6, f"=IFERROR(D{rr}/B{rr},0)").number_format = FMT_PCT
        for cc in range(1, 7):
            c = ws_cust.cell(rr, cc); c.border = total_border if i == 2 else thin_border
            if i == 2: c.fill = FILL_LIGHT; c.font = F_BOLD

    ws_cust.cell(10, 1, "RFM-Style Customer Segmentation (40,000 Customers)").font = F_SEC
    style_header_row(ws_cust, 11, 1, ["Segment", "Customers", "Cust Share %", "Completed Orders", "Gross Rev", "CM2", "Avg CM2/Cust", "Retention Action"])
    actions = [
        "VIP early access + bundle upsells (no coupons)",
        "45-day replenishment nudge + routine pairing",
        "Onboarding education + 2nd-order serum nudge",
        "Win-back WhatsApp/email with targeted perk",
        "Low-cost automated win-back; avoid paid retargeting",
        "Audit COD/address verification; fix return root cause",
    ]
    for i in range(6):
        r = 12 + i
        src = 55 + i
        ws_cust.cell(r, 1, f"=Raw_Segments!A{src}").font = F_BOLD
        ws_cust.cell(r, 2, f"=Raw_Segments!B{src}").number_format = FMT_INT
        ws_cust.cell(r, 3, f"=IFERROR(B{r}/$B$18,0)").number_format = FMT_PCT
        ws_cust.cell(r, 4, f"=Raw_Segments!C{src}").number_format = FMT_INT
        ws_cust.cell(r, 5, f"=Raw_Segments!D{src}").number_format = FMT_INR
        ws_cust.cell(r, 6, f"=Raw_Segments!E{src}").number_format = FMT_INR
        ws_cust.cell(r, 7, f"=IFERROR(F{r}/B{r},0)").number_format = FMT_INR
        ws_cust.cell(r, 8, actions[i]).font = F_NOTE
        for cc in range(1, 9):
            ws_cust.cell(r, cc).border = thin_border
    ws_cust.cell(18, 1, "TOTAL").font = F_BOLD
    for cc in (2, 4, 5, 6):
        colL = get_column_letter(cc)
        ws_cust.cell(18, cc, f"=SUM({colL}12:{colL}17)").number_format = FMT_INT if cc in (2, 4) else FMT_INR
    ws_cust.cell(18, 3, "=SUM(C12:C17)").number_format = FMT_PCT
    ws_cust.cell(18, 7, "=IFERROR(F18/B18,0)").number_format = FMT_INR
    for cc in range(1, 9):
        c = ws_cust.cell(18, cc); c.fill = FILL_LIGHT; c.border = total_border; c.font = F_BOLD

    # Mature repeat rate card
    ws_cust.cell(20, 1, "Mature >=180d Cohort Repeat Rate:").font = F_BOLD
    ws_cust.cell(20, 2, "=IFERROR(SUM(Raw_Segments!I38:I42)/SUM(Raw_Segments!H38:H42),0)").number_format = FMT_PCT
    ws_cust.cell(20, 2).font = F_BOLD

    bc_rfm = BarChart()
    bc_rfm.type = "bar"
    bc_rfm.title = "Total CM2 Profit (₹) by Customer Segment"
    bc_rfm.add_data(Reference(ws_cust, min_col=6, max_col=6, min_row=11, max_row=17), titles_from_data=True)
    bc_rfm.set_categories(Reference(ws_cust, min_col=1, min_row=12, max_row=17))
    bc_rfm.series[0].graphicalProperties.solidFill = "2A7B88"
    bc_rfm.width = 18; bc_rfm.height = 9
    ws_cust.add_chart(bc_rfm, "A22")
    auto_width(ws_cust, {1: 27, 2: 13, 3: 13, 4: 15, 5: 14, 6: 14, 7: 14, 8: 44})

    # -------------------------------------------------------------------------
    # SHEET 10: Marketing_Analysis (ROAS vs POAS + Attribution Caveat)
    # -------------------------------------------------------------------------
    add_banner(ws_mkt, 11, "Marketing Intelligence — ROAS vs Contribution-Adjusted Return (POAS)", "CRITICAL: Attributed ROAS is NOT causal incremental profit!")
    style_header_row(ws_mkt, 4, 1, ["Channel", "New Cust", "Spend (₹)", "Paid CAC", "Plat. ROAS", "DB Attr ROAS", "O1 POAS", "Cohort POAS", "O1 CM3 (₹)", "Repeat %", "Verdict"])
    for i in range(5):
        r = 5 + i; s = 38 + i
        ws_mkt.cell(r, 1, f"=Raw_Segments!A{s}").font = F_BOLD
        ws_mkt.cell(r, 2, f"=Raw_Segments!B{s}").number_format = FMT_INT
        ws_mkt.cell(r, 3, f"=Raw_Segments!C{s}").number_format = FMT_INR
        ws_mkt.cell(r, 4, f'=IF(C{r}=0,0,IFERROR(C{r}/B{r},0))').number_format = FMT_INR
        ws_mkt.cell(r, 5, f'=IF(C{r}=0,"-",IFERROR(Raw_Segments!D{s}/C{r},0))').number_format = FMT_MULT
        ws_mkt.cell(r, 6, f'=IF(C{r}=0,"-",IFERROR(Raw_Segments!E{s}/C{r},0))').number_format = FMT_MULT
        ws_mkt.cell(r, 7, f'=IF(C{r}=0,"-",IFERROR(Raw_Segments!F{s}/C{r},0))').number_format = FMT_MULT
        ws_mkt.cell(r, 8, f'=IF(C{r}=0,"-",IFERROR(Raw_Segments!G{s}/C{r},0))').number_format = FMT_MULT
        ws_mkt.cell(r, 9, f"=Raw_Segments!F{s}-C{r}").number_format = FMT_INR
        ws_mkt.cell(r, 10, f"=IFERROR(Raw_Segments!I{s}/Raw_Segments!H{s},0)").number_format = FMT_PCT
        ws_mkt.cell(r, 11, f'=IF(C{r}=0,"Best Free Engine",IF(G{r}>=1,"Order-1 Profitable",IF(H{r}>=1.4,"Payback on Repeat","Thin / At Risk")))')
        for cc in range(1, 12):
            ws_mkt.cell(r, cc).border = thin_border
    ws_mkt.cell(10, 1, "TOTAL / BLENDED").font = F_BOLD
    ws_mkt.cell(10, 2, "=SUM(B5:B9)").number_format = FMT_INT
    ws_mkt.cell(10, 3, "=SUM(C5:C9)").number_format = FMT_INR
    ws_mkt.cell(10, 4, "=IFERROR(C10/SUM(B5:B8),0)").number_format = FMT_INR
    ws_mkt.cell(10, 5, "=IFERROR(SUM(Raw_Segments!D38:D41)/C10,0)").number_format = FMT_MULT
    ws_mkt.cell(10, 6, "=IFERROR(SUM(Raw_Segments!E38:E41)/C10,0)").number_format = FMT_MULT
    ws_mkt.cell(10, 7, "=IFERROR(SUM(Raw_Segments!F38:F41)/C10,0)").number_format = FMT_MULT
    ws_mkt.cell(10, 8, "=IFERROR(SUM(Raw_Segments!G38:G41)/C10,0)").number_format = FMT_MULT
    ws_mkt.cell(10, 9, "=SUM(I5:I8)").number_format = FMT_INR
    ws_mkt.cell(10, 10, "=IFERROR(SUM(Raw_Segments!I38:I42)/SUM(Raw_Segments!H38:H42),0)").number_format = FMT_PCT
    for cc in range(1, 12):
        c = ws_mkt.cell(10, cc); c.fill = FILL_LIGHT; c.border = total_border; c.font = F_BOLD
    ws_mkt.conditional_formatting.add("I5:I9", CellIsRule(operator="lessThan", formula=["0"], fill=FILL_RED))

    # Caveat Callout Box
    ws_mkt.merge_cells("A12:K14")
    cav = ws_mkt.cell(12, 1,
        "ATTRIBUTION vs INCREMENTALITY CAVEAT (Correlation ≠ Attribution ≠ Causation):\n"
        "• Platform-reported ROAS (Col E) inflates conversions via view-through / cross-channel double-counting — e.g., Meta & Affiliates look stellar on ROAS yet lose money on Order-1 CM3 (Col I).\n"
        "• Google's strong POAS includes Brand Search harvesting existing demand triggered by Meta/Influencers/word-of-mouth. Do NOT blindly kill top-of-funnel spend without geo-holdout or conversion-lift tests."
    )
    cav.fill = FILL_AMBER; cav.font = Font(name="Calibri", size=9, color="78350F")
    cav.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    for rr in range(12, 15):
        for cc in range(1, 12):
            ws_mkt.cell(rr, cc).border = thin_border

    bc_mkt = BarChart()
    bc_mkt.title = "Paid Channels: Platform ROAS vs DB ROAS vs Order-1 POAS vs Cohort POAS"
    for col_i, clr in [(5, "94A3B8"), (6, "4C78A8"), (7, "E45756"), (8, "54A24B")]:
        bc_mkt.add_data(Reference(ws_mkt, min_col=col_i, max_col=col_i, min_row=4, max_row=8), titles_from_data=True)
        bc_mkt.series[-1].graphicalProperties.solidFill = clr
    bc_mkt.set_categories(Reference(ws_mkt, min_col=1, min_row=5, max_row=8))
    bc_mkt.y_axis.number_format = '0.0"x"'
    bc_mkt.width = 21; bc_mkt.height = 10
    ws_mkt.add_chart(bc_mkt, "A16")
    auto_width(ws_mkt, {1: 16, 2: 10, 3: 14, 4: 11, 5: 11, 6: 12, 7: 11, 8: 12, 9: 13, 10: 10, 11: 19})

    # -------------------------------------------------------------------------
    # SHEET 11: Discount_Analysis (First-Order Discount Band)
    # -------------------------------------------------------------------------
    add_banner(ws_disc, 9, "Discount Analysis — First-Order Discount Depth vs Repeat & CLV", "Mature >=180-day acquisition cohorts | Observational association (note self-selection caveat)")
    style_header_row(ws_disc, 4, 1, ["Discount Band", "Customers", "Cust Share %", "Avg Disc %", "O1 CM2 %", "O1 Return %", "Repeat Rate %", "Avg Net CLV (₹)", "Insight"])
    disc_notes = ["Highest loyalty & CLV", "Sweet spot — mild nudge", "Margin & repeat dip", "Worst repeat & CLV!"]
    for i in range(4):
        r = 5 + i; s = 47 + i
        ws_disc.cell(r, 1, f"=Raw_Segments!A{s}").font = F_BOLD
        ws_disc.cell(r, 2, f"=Raw_Segments!B{s}").number_format = FMT_INT
        ws_disc.cell(r, 3, f"=IFERROR(B{r}/$B$9,0)").number_format = FMT_PCT
        ws_disc.cell(r, 4, f"=Raw_Segments!C{s}").number_format = FMT_PCT
        ws_disc.cell(r, 5, f"=IFERROR(Raw_Segments!E{s}/Raw_Segments!F{s},0)").number_format = FMT_PCT
        ws_disc.cell(r, 6, f"=IFERROR(Raw_Segments!H{s}/Raw_Segments!G{s},0)").number_format = FMT_PCT
        ws_disc.cell(r, 7, f"=IFERROR(Raw_Segments!I{s}/B{r},0)").number_format = FMT_PCT
        ws_disc.cell(r, 8, f"=IFERROR(Raw_Segments!J{s}/B{r},0)").number_format = FMT_INR
        ws_disc.cell(r, 9, disc_notes[i]).font = F_NOTE
        for cc in range(1, 10):
            ws_disc.cell(r, cc).border = thin_border
    ws_disc.cell(9, 1, "TOTAL / BLENDED").font = F_BOLD
    ws_disc.cell(9, 2, "=SUM(B5:B8)").number_format = FMT_INT
    ws_disc.cell(9, 3, "=SUM(C5:C8)").number_format = FMT_PCT
    ws_disc.cell(9, 4, "=IFERROR(SUMPRODUCT(B5:B8,D5:D8)/B9,0)").number_format = FMT_PCT
    ws_disc.cell(9, 5, "=IFERROR(SUM(Raw_Segments!E47:E50)/SUM(Raw_Segments!F47:F50),0)").number_format = FMT_PCT
    ws_disc.cell(9, 6, "=IFERROR(SUM(Raw_Segments!H47:H50)/SUM(Raw_Segments!G47:G50),0)").number_format = FMT_PCT
    ws_disc.cell(9, 7, "=IFERROR(SUM(Raw_Segments!I47:I50)/B9,0)").number_format = FMT_PCT
    ws_disc.cell(9, 8, "=IFERROR(SUM(Raw_Segments!J47:J50)/B9,0)").number_format = FMT_INR
    for cc in range(1, 10):
        c = ws_disc.cell(9, cc); c.fill = FILL_LIGHT; c.border = total_border; c.font = F_BOLD

    bc_d = BarChart()
    bc_d.title = "Avg Customer Net CLV (₹) by First-Order Discount Band"
    bc_d.add_data(Reference(ws_disc, min_col=8, max_col=8, min_row=4, max_row=8), titles_from_data=True)
    bc_d.set_categories(Reference(ws_disc, min_col=1, min_row=5, max_row=8))
    bc_d.series[0].graphicalProperties.solidFill = "4C78A8"
    bc_d.width = 16; bc_d.height = 9
    ws_disc.add_chart(bc_d, "A11")
    auto_width(ws_disc, {1: 16, 2: 11, 3: 12, 4: 11, 5: 11, 6: 12, 7: 13, 8: 15, 9: 24})

    # -------------------------------------------------------------------------
    # SHEET 12: Geography_Analysis (28 clean cities)
    # -------------------------------------------------------------------------
    add_banner(ws_geo, 12, "Geography Analysis — City Revenue vs Contribution Margin & RTO", "All 28 standardised Indian cities | Flags high-revenue cities with thin CM3 % (<14%)")
    style_header_row(ws_geo, 4, 1, ["City", "Tier", "Orders", "Gross Rev", "Net Rev", "COD %", "RTO %", "Ret %", "Ship/Order", "CM3 (₹)", "CM3 %", "Flag"])
    for i in range(len(city)):
        r = 5 + i; s = 6 + i
        ws_geo.cell(r, 1, f"=Raw_Segments!A{s}").font = F_LINK
        ws_geo.cell(r, 2, f"=Raw_Segments!B{s}").font = F_LINK
        ws_geo.cell(r, 3, f"=Raw_Segments!C{s}").number_format = FMT_INT
        ws_geo.cell(r, 4, f"=Raw_Segments!E{s}").number_format = FMT_INR
        ws_geo.cell(r, 5, f"=Raw_Segments!F{s}").number_format = FMT_INR
        ws_geo.cell(r, 6, f"=IFERROR(Raw_Segments!M{s}/C{r},0)").number_format = FMT_PCT
        ws_geo.cell(r, 7, f"=IFERROR(Raw_Segments!N{s}/C{r},0)").number_format = FMT_PCT
        ws_geo.cell(r, 8, f"=IFERROR(Raw_Segments!O{s}/(C{r}-Raw_Segments!N{s}),0)").number_format = FMT_PCT
        ws_geo.cell(r, 9, f"=IFERROR((Raw_Segments!I{s}+Raw_Segments!J{s})/C{r},0)").number_format = FMT_INR
        ws_geo.cell(r, 10, f"=Raw_Segments!F{s}-Raw_Segments!G{s}-Raw_Segments!H{s}-Raw_Segments!I{s}-Raw_Segments!J{s}-Raw_Segments!K{s}-Raw_Segments!L{s}").number_format = FMT_INR
        ws_geo.cell(r, 11, f"=IFERROR(J{r}/E{r},0)").number_format = FMT_PCT
        ws_geo.cell(r, 12, f'=IF(AND(D{r}>=1800000,K{r}<0.14),"High Rev / Low CM3!",IF(K{r}>=0.21,"Healthy Core","Monitor"))')
        for cc in range(1, 13):
            cell = ws_geo.cell(r, cc); cell.border = thin_border
            if i % 2: cell.fill = FILL_ZEBRA
    tr_g = 33
    ws_geo.cell(tr_g, 1, "TOTAL").font = F_BOLD
    for cc in (3, 4, 5, 10):
        colL = get_column_letter(cc)
        ws_geo.cell(tr_g, cc, f"=SUM({colL}5:{colL}32)").number_format = FMT_INT if cc == 3 else FMT_INR
    ws_geo.cell(tr_g, 6, "=IFERROR(SUM(Raw_Segments!M6:M33)/C33,0)").number_format = FMT_PCT
    ws_geo.cell(tr_g, 7, "=IFERROR(SUM(Raw_Segments!N6:N33)/C33,0)").number_format = FMT_PCT
    ws_geo.cell(tr_g, 8, "=IFERROR(SUM(Raw_Segments!O6:O33)/(C33-SUM(Raw_Segments!N6:N33)),0)").number_format = FMT_PCT
    ws_geo.cell(tr_g, 9, "=IFERROR((SUM(Raw_Segments!I6:I33)+SUM(Raw_Segments!J6:J33))/C33,0)").number_format = FMT_INR
    ws_geo.cell(tr_g, 11, "=IFERROR(J33/E33,0)").number_format = FMT_PCT
    for cc in range(1, 13):
        c = ws_geo.cell(tr_g, cc); c.fill = FILL_LIGHT; c.border = total_border; c.font = F_BOLD
    ws_geo.conditional_formatting.add("K5:K32", ColorScaleRule(start_type="num", start_value=0.08, start_color="F87171", mid_type="num", mid_value=0.17, mid_color="FDE68A", end_type="num", end_value=0.24, end_color="6EE7B7"))

    bc_g = BarChart()
    bc_g.title = "Top 14 Cities — CM3 Margin % (Notice Tier-2 RTO Hotspots!)"
    bc_g.add_data(Reference(ws_geo, min_col=11, max_col=11, min_row=4, max_row=18), titles_from_data=True)
    bc_g.set_categories(Reference(ws_geo, min_col=1, min_row=5, max_row=18))
    bc_g.series[0].graphicalProperties.solidFill = "2A7B88"
    bc_g.y_axis.number_format = "0%"
    bc_g.width = 21; bc_g.height = 10
    ws_geo.add_chart(bc_g, "A35")
    ws_geo.freeze_panes = "C5"
    auto_width(ws_geo, {1: 15, 2: 8, 3: 9, 4: 13, 5: 13, 6: 8, 7: 8, 8: 8, 9: 11, 10: 13, 11: 9, 12: 20})

    # -------------------------------------------------------------------------
    # SHEET 13: Break_Even
    # -------------------------------------------------------------------------
    add_banner(ws_bep, 6, "Break-Even Analysis — Monthly Orders & Net Revenue Required", "Uses CM3 Margin % (NOT Gross Margin %!) to avoid understating break-even")
    style_header_row(ws_bep, 4, 1, ["Metric (Monthly Avg)", "Year 1 (12m)", "Year 2 (12m)", "Blended 24m", "Formula Logic"])
    bep_rows = [
        ("Fixed Operating Costs / mo", '=SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$W$5:$W$76)/12', '=SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$W$5:$W$76)/12', "=KPI_Calc!W77/24", FMT_INR, "Operating costs"),
        ("Placed Orders / mo", '=SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$D$5:$D$76)/12', '=SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$D$5:$D$76)/12', "=KPI_Calc!D77/24", FMT_INT, "Actual avg orders"),
        ("Realised Net Revenue / Order", '=IFERROR(SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$K$5:$K$76)/SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$D$5:$D$76),0)', '=IFERROR(SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$K$5:$K$76)/SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$D$5:$D$76),0)', "=IFERROR(KPI_Calc!K77/KPI_Calc!D77,0)", FMT_INR_DEC, "Net Rev ÷ Orders"),
        ("Total Variable Cost / Order", "=B7-B9", "=C7-C9", "=D7-D9", FMT_INR_DEC, "COGS+Fees+Ship+Pkg+PG+Ads"),
        ("CM3 Profit / Order", '=IFERROR(SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$U$5:$U$76)/SUMIF(KPI_Calc!$B$5:$B$76,"Year 1",KPI_Calc!$D$5:$D$76),0)', '=IFERROR(SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$U$5:$U$76)/SUMIF(KPI_Calc!$B$5:$B$76,"Year 2",KPI_Calc!$D$5:$D$76),0)', "=IFERROR(KPI_Calc!U77/KPI_Calc!D77,0)", FMT_INR_DEC, "CM3 ÷ Orders"),
        ("CM3 Margin %", "=IFERROR(B9/B7,0)", "=IFERROR(C9/C7,0)", "=IFERROR(D9/D7,0)", FMT_PCT, "CM3 ÷ Net Rev"),
        ("BREAK-EVEN ORDERS / MO", "=IFERROR(B5/B9,0)", "=IFERROR(C5/C9,0)", "=IFERROR(D5/D9,0)", FMT_INT, "Fixed ÷ CM3/Order"),
        ("BREAK-EVEN NET REV / MO", "=IFERROR(B5/B10,0)", "=IFERROR(C5/C10,0)", "=IFERROR(D5/D10,0)", FMT_INR, "Fixed ÷ CM3 Margin %"),
        ("Margin of Safety % (Orders)", "=IFERROR((B6-B11)/B6,0)", "=IFERROR((C6-C11)/C6,0)", "=IFERROR((D6-D11)/D6,0)", FMT_PCT, "(Actual−BEP) ÷ Actual"),
    ]
    for i, (lbl, f1, f2, f3, nf, note) in enumerate(bep_rows):
        rr = 5 + i
        is_hi = lbl.startswith("BREAK-EVEN")
        ws_bep.cell(rr, 1, lbl).font = F_BOLD if is_hi else F_BODY
        ws_bep.cell(rr, 2, f1).number_format = nf
        ws_bep.cell(rr, 3, f2).number_format = nf
        ws_bep.cell(rr, 4, f3).number_format = nf
        ws_bep.cell(rr, 5, note).font = F_NOTE
        for cc in range(1, 6):
            c = ws_bep.cell(rr, cc); c.border = total_border if is_hi else thin_border
            if is_hi: c.fill = FILL_LIGHT; c.font = F_BOLD

    # Break-even curve (rows 16..27) using Year 2 unit economics!
    ws_bep.cell(15, 1, "Year 2 Break-Even Curve (Monthly Orders vs Net Rev & Total Cost)").font = F_SEC
    style_header_row(ws_bep, 16, 1, ["Monthly Orders", "Net Revenue", "Total Variable Cost", "Fixed Cost", "Total Cost", "Operating Profit"])
    for i, ords in enumerate(range(1500, 6500, 500)):
        rr = 17 + i
        ws_bep.cell(rr, 1, ords).number_format = FMT_INT
        ws_bep.cell(rr, 2, f"=A{rr}*$C$7").number_format = FMT_INR
        ws_bep.cell(rr, 3, f"=A{rr}*$C$8").number_format = FMT_INR
        ws_bep.cell(rr, 4, "=$C$5").number_format = FMT_INR
        ws_bep.cell(rr, 5, f"=C{rr}+D{rr}").number_format = FMT_INR
        ws_bep.cell(rr, 6, f"=B{rr}-E{rr}").number_format = FMT_INR
        for cc in range(1, 7):
            ws_bep.cell(rr, cc).border = thin_border
    lc_bep = LineChart()
    lc_bep.title = "Year 2 Break-Even Point (Net Revenue vs Total Cost)"
    lc_bep.add_data(Reference(ws_bep, min_col=2, max_col=2, min_row=16, max_row=26), titles_from_data=True)
    lc_bep.add_data(Reference(ws_bep, min_col=5, max_col=5, min_row=16, max_row=26), titles_from_data=True)
    lc_bep.set_categories(Reference(ws_bep, min_col=1, min_row=17, max_row=26))
    lc_bep.series[0].graphicalProperties.line.solidFill = "54A24B"
    lc_bep.series[1].graphicalProperties.line.solidFill = "E45756"
    lc_bep.width = 18; lc_bep.height = 9
    ws_bep.add_chart(lc_bep, "A28")
    auto_width(ws_bep, {1: 28, 2: 15, 3: 15, 4: 15, 5: 25, 6: 15})

    # -------------------------------------------------------------------------
    # SHEET 14: Scenario_Model (Blue Editable Inputs + Sensitivity + 6 Scenarios)
    # -------------------------------------------------------------------------
    add_banner(ws_scen, 9, "Scenario & Sensitivity Model — Editable What-If Levers (24-Month Base)", "BLUE font / YELLOW fill = editable inputs | Note: Spend-shift assumes diminishing returns & needs geo-test!")
    ws_scen.cell(4, 1, "Interactive What-If Levers (Edit Yellow Cells)").font = F_SEC
    style_header_row(ws_scen, 5, 1, ["Lever", "Input Value", "Unit", "Assumption / Caveat"])
    levers = [
        ("Shipping Cost % Change (Fwd + Rev)", 0.0, FMT_PCT, "e.g. +10% fuel/courier hike"),
        ("Avg Discount Rate Change (pp on GMV)", 0.0, '+0.0%;-0.0%;0.0%', "e.g. -3% = tighter promo cap"),
        ("Return Rate % Change (relative)", 0.0, FMT_PCT, "e.g. -20% = fix defect & sizing/info"),
        ("RTO Rate % Change (relative)", 0.0, FMT_PCT, "e.g. -25% = OTP + COD fee on hotspots"),
        ("COGS % Change", 0.0, FMT_PCT, "e.g. -5% supplier renegotiation"),
        ("Marketing Shift: Meta → Google (₹)", 0.0, FMT_INR, "Net POAS delta × diminishing-returns factor"),
        ("Diminishing-Returns Factor on Shifted ₹", 0.70, FMT_PCT, "Conservative haircut (not linear!)"),
        ("Fixed Operating Cost % Change", 0.0, FMT_PCT, "e.g. -5% overhead discipline"),
    ]
    for i, (lbl, val, nf, note) in enumerate(levers):
        rr = 6 + i
        ws_scen.cell(rr, 1, lbl).font = F_BODY; ws_scen.cell(rr, 1).border = thin_border
        ci = ws_scen.cell(rr, 2, val); ci.font = F_INPUT; ci.fill = FILL_INPUT; ci.number_format = nf; ci.border = thin_border
        ws_scen.cell(rr, 3, "Edit").font = F_NOTE; ws_scen.cell(rr, 3).border = thin_border
        ws_scen.cell(rr, 4, note).font = F_NOTE; ws_scen.cell(rr, 4).border = thin_border

    # Base vs Revised P&L (rows 16..27) — Right next to levers or below
    ws_scen.cell(15, 1, "Base vs Revised Scenario P&L (24 Months)").font = F_SEC
    style_header_row(ws_scen, 16, 1, ["Line Item", "Base (24m)", "Scenario Output", "Δ vs Base (₹)", "Δ vs Base (%)"])
    # Key Base cells referenced cleanly:
    # B17=GMV, B18=NetRev, B19=NetCOGS, B20=ChFee, B21=Shipping, B22=Pkg+PG, B23=CM2, B24=MktSpend, B25=CM3, B26=Fixed, B27=OpProfit
    scen_lines = [
        ("GMV (MRP, incl. GST)", "=KPI_Calc!E77", "=B17", False),
        ("Realised Net Revenue (ex-GST)", "=KPI_Calc!K77", "=B18-(B17*B7)/1.18-(SUM(Raw_Monthly_Ch!K5:K76)*B8)-(SUM(Raw_Monthly_Ch!L5:L76)*B9)", True),
        ("Net COGS (after RTO recovery)", "=KPI_Calc!L77", "=B19*(1+B10)-(SUM(Raw_Monthly_Ch!N5:N76)*B9)", False),
        ("Channel Fees", "=KPI_Calc!O77", "=B20", False),
        ("Shipping (Fwd + Rev)", "=KPI_Calc!P77", "=SUM(Raw_Monthly_Ch!Q5:Q76)*(1+B6)+SUM(Raw_Monthly_Ch!R5:R76)*(1+B6)*(1+0.5*B8+0.5*B9)", False),
        ("Packaging + PG/COD Fees", "=KPI_Calc!Q77", "=B22", False),
        ("Pre-Mktg Contribution (CM2)", "=B18-B19-B20-B21-B22", "=C18-C19-C20-C21-C22+(B11*(Marketing_Analysis!H6-Marketing_Analysis!H5)*B12)", True),
        ("Marketing Spend", "=KPI_Calc!T77", "=B24", False),
        ("Contribution Profit (CM3)", "=B23-B24", "=C23-C24", True),
        ("Fixed Operating Costs", "=KPI_Calc!W77", "=B26*(1+B13)", False),
        ("Operating Profit (EBITDA proxy)", "=B25-B26", "=C25-C26", True),
    ]
    for i, (lbl, fb, fc, is_tot) in enumerate(scen_lines):
        rr = 17 + i
        ws_scen.cell(rr, 1, lbl).font = F_BOLD if is_tot else F_BODY
        ws_scen.cell(rr, 2, fb).number_format = FMT_INR
        ws_scen.cell(rr, 3, fc).number_format = FMT_INR
        ws_scen.cell(rr, 4, f"=C{rr}-B{rr}").number_format = FMT_INR
        ws_scen.cell(rr, 5, f"=IFERROR((C{rr}-B{rr})/ABS(B{rr}),0)").number_format = FMT_PCT
        for cc in range(1, 6):
            c = ws_scen.cell(rr, cc); c.border = total_border if is_tot else thin_border
            if is_tot: c.fill = FILL_LIGHT; c.font = F_BOLD

    # 2D Formula Sensitivity Table: Shipping % change (rows) × Discount pp change (cols) → Operating Profit (₹L)!
    ws_scen.cell(29, 1, "Sensitivity Matrix: Operating Profit (₹) — Shipping Cost Δ (rows) × Discount Δ (cols)").font = F_SEC
    disc_deltas = [-0.04, -0.02, 0.0, 0.02, 0.04]
    ship_deltas = [-0.10, -0.05, 0.0, 0.10, 0.20]
    ws_scen.cell(30, 1, "Ship \\ Disc").font = F_HDR; ws_scen.cell(30, 1).fill = FILL_NAVY; ws_scen.cell(30, 1).alignment = Alignment(horizontal="center")
    for j, dd in enumerate(disc_deltas, 2):
        c = ws_scen.cell(30, j, dd); c.font = F_HDR; c.fill = FILL_NAVY; c.number_format = '+0%;-0%;0%'; c.alignment = Alignment(horizontal="center")
    for i, sd in enumerate(ship_deltas):
        rr = 31 + i
        rh = ws_scen.cell(rr, 1, sd); rh.font = F_BOLD; rh.fill = FILL_LIGHT; rh.number_format = '+0%;-0%;0%'; rh.alignment = Alignment(horizontal="center"); rh.border = thin_border
        for j in range(2, 7):
            colL = get_column_letter(j)
            # Live formula directly on Base totals!
            fml = f"=$B$27-($B$17*{colL}$30)/1.18-($B$21*$A{rr})"
            c = ws_scen.cell(rr, j, fml); c.number_format = FMT_INR; c.border = thin_border
    ws_scen.conditional_formatting.add("B31:F35", ColorScaleRule(start_type="num", start_value=-3000000, start_color="F87171", mid_type="num", mid_value=0, mid_color="FDE68A", end_type="num", end_value=3500000, end_color="6EE7B7"))

    # Pre-built Named Scenarios Comparison Table (rows 38..44)
    ws_scen.cell(37, 1, "Named Strategic Scenarios Summary (24 Months — Independent Formulas)").font = F_SEC
    style_header_row(ws_scen, 38, 1, ["Scenario", "Ship Δ", "Disc Δ", "RTO Δ", "Mkt Shift", "Revised CM3", "Revised Op Profit", "Δ vs Base"])
    preset = [
        ("Base Case", 0.0, 0.0, 0.0, 0.0),
        ("A. Shipping Costs +10%", 0.10, 0.0, 0.0, 0.0),
        ("B. Shift ₹15L Meta → Google (70% eff.)", 0.0, 0.0, 0.0, 1500000.0),
        ("C. Discount Cap (−3 pp avg)", 0.0, -0.03, 0.0, 0.0),
        ("D. RTO Reduction (−25% via OTP/COD)", 0.0, 0.0, -0.25, 0.0),
        ("E. Combined Turnaround Plan (B+C+D)", 0.0, -0.03, -0.25, 1500000.0),
    ]
    for i, (nm, sh, ds, rt_d, mk) in enumerate(preset):
        rr = 39 + i
        ws_scen.cell(rr, 1, nm).font = F_BOLD if i in (0, 5) else F_BODY
        ws_scen.cell(rr, 2, sh).number_format = '+0%;-0%;0%'
        ws_scen.cell(rr, 3, ds).number_format = '+0%;-0%;0%'
        ws_scen.cell(rr, 4, rt_d).number_format = '+0%;-0%;0%'
        ws_scen.cell(rr, 5, mk).number_format = FMT_INR
        # CM3 formula mirrors Scenario Output logic above (using $B$17..$B$26)
        cm3_fml = (
            f"=$B$25-($B$17*C{rr})/1.18-(SUM(Raw_Monthly_Ch!$L$5:$L$76)*D{rr})"
            f"+(SUM(Raw_Monthly_Ch!$N$5:$N$76)*D{rr})"
            f"-(SUM(Raw_Monthly_Ch!$Q$5:$Q$76)*B{rr}+SUM(Raw_Monthly_Ch!$R$5:$R$76)*((1+B{rr})*(1+0.5*D{rr})-1))"
            f"+(E{rr}*(Marketing_Analysis!$H$6-Marketing_Analysis!$H$5)*$B$12)"
        )
        ws_scen.cell(rr, 6, cm3_fml).number_format = FMT_INR
        ws_scen.cell(rr, 7, f"=F{rr}-$B$26").number_format = FMT_INR
        ws_scen.cell(rr, 8, f"=G{rr}-$B$27").number_format = FMT_INR
        for cc in range(1, 9):
            c = ws_scen.cell(rr, cc); c.border = total_border if i == 5 else thin_border
            if i == 5: c.fill = FILL_LIGHT; c.font = F_BOLD
    auto_width(ws_scen, {1: 35, 2: 14, 3: 14, 4: 13, 5: 14, 6: 15, 7: 16, 8: 15, 9: 12})

    # -------------------------------------------------------------------------
    # SHEET 15: Checks (Reconciliation Audit + Manual PivotTable Instructions)
    # -------------------------------------------------------------------------
    add_banner(ws_chk, 6, "Reconciliation Checks & PivotTable Build Guide", "Every Excel sheet MUST reconcile to data/raw Control Totals (Diff ≈ ₹0)")
    style_header_row(ws_chk, 4, 1, ["Reconciliation Check", "Excel Value", "data/raw Control", "Difference", "Status", "Tolerance"])
    chk_rows = [
        ("Placed Orders (KPI_Calc vs raw)", "=KPI_Calc!D77", "=Raw_Segments!L65", 0, FMT_INT),
        ("GMV (KPI_Calc vs raw)", "=KPI_Calc!E77", "=Raw_Segments!L66", 1.0, FMT_INR_DEC),
        ("Gross Revenue (KPI_Calc vs raw)", "=KPI_Calc!H77", "=Raw_Segments!L67", 1.0, FMT_INR_DEC),
        ("Realised Net Revenue (KPI_Calc vs raw)", "=KPI_Calc!K77", "=Raw_Segments!L68", 1.0, FMT_INR_DEC),
        ("Net COGS (KPI_Calc vs raw)", "=KPI_Calc!L77", "=Raw_Segments!L69", 1.0, FMT_INR_DEC),
        ("Pre-Mktg CM2 (KPI_Calc vs raw)", "=KPI_Calc!R77", "=Raw_Segments!L70", 1.0, FMT_INR_DEC),
        ("Marketing Spend (KPI_Calc vs raw)", "=KPI_Calc!T77", "=Raw_Segments!L71", 1.0, FMT_INR_DEC),
        ("Marketing Spend (Marketing_Analysis vs raw)", "=Marketing_Analysis!C10", "=Raw_Segments!L71", 1.0, FMT_INR_DEC),
        ("CM3 Profit (KPI_Calc vs raw)", "=KPI_Calc!U77", "=Raw_Segments!L72", 1.0, FMT_INR_DEC),
        ("CM3 Profit (Product_Profitability vs raw)", "=Product_Profitability!K41", "=Raw_Segments!L72", 1.0, FMT_INR_DEC),
        ("CM3 Profit (Geography_Analysis vs raw)", "=Geography_Analysis!J33", "=Raw_Segments!L72", 1.0, FMT_INR_DEC),
        ("Fixed Costs (KPI_Calc vs raw)", "=KPI_Calc!W77", "=Raw_Segments!L73", 1.0, FMT_INR_DEC),
        ("Operating Profit (KPI_Calc vs raw)", "=KPI_Calc!X77", "=Raw_Segments!L74", 1.0, FMT_INR_DEC),
        ("Operating Profit (Scenario Base vs raw)", "=Scenario_Model!B27", "=Raw_Segments!L74", 1.0, FMT_INR_DEC),
        ("Total Customers (Customer_Analysis vs raw)", "=Customer_Analysis!B18", "=Raw_Segments!L75", 0, FMT_INT),
        ("Mature Cohort Buyers (Discount_Analysis vs raw)", "=Discount_Analysis!B9", "=Raw_Segments!L76", 0, FMT_INT),
    ]
    for i, (lbl, f_ex, f_raw, tol, nf) in enumerate(chk_rows):
        rr = 5 + i
        ws_chk.cell(rr, 1, lbl).font = F_BODY
        ws_chk.cell(rr, 2, f_ex).number_format = nf
        ws_chk.cell(rr, 3, f_raw).number_format = nf
        ws_chk.cell(rr, 4, f"=B{rr}-C{rr}").number_format = nf
        ws_chk.cell(rr, 5, f'=IF(ABS(D{rr})<={max(tol,0.05)},"PASS","FAIL")').font = F_BOLD
        ws_chk.cell(rr, 6, f"<= {tol}").font = F_NOTE
        for cc in range(1, 7):
            ws_chk.cell(rr, cc).border = thin_border
    ws_chk.conditional_formatting.add("E5:E20", CellIsRule(operator="equal", formula=['"PASS"'], fill=FILL_GREEN))
    ws_chk.conditional_formatting.add("E5:E20", CellIsRule(operator="equal", formula=['"FAIL"'], fill=FILL_RED))

    ws_chk.cell(22, 1, "Manual PivotTable Instructions (openpyxl cannot author native Excel PivotTables reliably)").font = F_SEC
    piv_steps = [
        "1. Monthly × Channel Pivot: Click inside tbl_monthly_ch (Raw_Monthly_Ch!A4) → Insert → PivotTable → New Sheet. Rows: month | Columns: sales_channel | Values: Sum of gross_rev, Sum of placed_orders, Sum of rto_orders. Add Slicer on year_lbl.",
        "2. SKU Category Pivot: Click inside tbl_sku (Raw_SKU!A4) → Insert → PivotTable. Rows: category, product_name | Values: Sum of units, Sum of net_rev, Sum of net_cogs, Sum of alloc_mkt. Sort by Net Rev desc.",
        "3. City Tier × RTO Pivot: Click inside tbl_city (Raw_Segments!A5) → Insert → PivotTable. Rows: shipping_city_tier, city_clean | Values: Sum of orders, Sum of cod_orders, Sum of rto_orders → Calculated Field: RTO% = rto_orders / orders.",
    ]
    for i, st in enumerate(piv_steps):
        ws_chk.merge_cells(start_row=23 + i, start_column=1, end_row=23 + i, end_column=6)
        c = ws_chk.cell(23 + i, 1, st); c.font = F_NOTE; c.fill = FILL_LIGHT
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        ws_chk.row_dimensions[23 + i].height = 28
        for cc in range(1, 7):
            ws_chk.cell(23 + i, cc).border = thin_border
    auto_width(ws_chk, {1: 42, 2: 18, 3: 18, 4: 13, 5: 10, 6: 12})

    # -------------------------------------------------------------------------
    # SHEET 1: README (built last so we can summarize sheet links cleanly)
    # -------------------------------------------------------------------------
    add_banner(ws_readme, 5, "Velora Beauty — Excel Business & Financial Analysis (Module 4)", "Single Source of Truth Workbook | All KPIs Live-Linked & Reconciled")
    ws_readme.cell(4, 1, "PROJECT DISCLAIMER").font = F_SEC
    ws_readme.merge_cells("A5:E6")
    dc = ws_readme.cell(5, 1,
        "SYNTHETIC DATA, NOT REAL COMPANY RESULTS. Velora Beauty is a fictional Indian D2C skincare brand. "
        "Because raw order_items has 145,151 unique rows (too heavy for responsive openpyxl Excel workbooks), "
        "Raw_Monthly_Ch, Raw_SKU, and Raw_Segments contain 100%-coverage aggregated Excel Tables covering ALL 76,188 placed orders "
        "across 24 months (2024-12-01 to 2026-11-30) — zero sampling, zero truncation, ₹0.00 reconciliation difference!"
    )
    dc.fill = FILL_AMBER; dc.font = Font(name="Calibri", size=9.5, bold=True, color="78350F")
    dc.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
    ws_readme.row_dimensions[5].height = 24; ws_readme.row_dimensions[6].height = 24

    ws_readme.cell(8, 1, "COLOUR LEGEND (Financial Modelling Convention)").font = F_SEC
    style_header_row(ws_readme, 9, 1, ["Style", "Meaning", "Where Used"])
    legend = [
        ("Blue Text + Yellow Fill", "Editable hardcoded input / scenario assumption", "Scenario_Model!B6:B13", F_INPUT, FILL_INPUT),
        ("Black Text", "Formula on the same sheet", "KPI_Calc, Scenarios, Totals", F_BODY, None),
        ("Green Text", "Cross-sheet formula link", "KPI_Calc, Executive_Summary, SKU/City tabs", F_LINK, None),
        ("Green / Red / Amber Fill", "Conditional formatting status / alert", "Checks, SKU CM3, City CM3 %", F_BOLD, FILL_GREEN),
    ]
    for i, (st, mn, wh, fnt, fl) in enumerate(legend):
        rr = 10 + i
        c1 = ws_readme.cell(rr, 1, st); c1.font = fnt; c1.border = thin_border
        if fl: c1.fill = fl
        ws_readme.cell(rr, 2, mn).border = thin_border
        ws_readme.cell(rr, 3, wh).border = thin_border

    ws_readme.cell(15, 1, "SHEET GUIDE (15 Tabs)").font = F_SEC
    style_header_row(ws_readme, 16, 1, ["#", "Sheet Name", "Purpose", "Primary Question Answered", "Formulas / Features"])
    guide = [
        (1, "README", "Overview, disclaimer, colour legend, sheet map", "How do I use this workbook?", "Static guide"),
        (2, "Raw_Monthly_Ch", "72-row Excel Table (24m × 3 channels)", "Input base (100% orders)", "Excel Table tbl_monthly_ch"),
        (3, "Raw_SKU", "36-row Excel Table (SKUs + inventory + defects)", "Input base for SKU tab", "Excel Table tbl_sku"),
        (4, "Raw_Segments", "Cities, Acq Channels, Discounts, RFM, OpEx, Controls", "Input base + raw audit totals", "6 Excel Tables"),
        (5, "KPI_Calc", "Month × Channel live P&L build-up", "Single source of truth calcs", "SUMIF, INDEX/MATCH, IFERROR"),
        (6, "Executive_Summary", "KPI cards, Y1 vs Y2 P&L, Verdict, Channel split", "Is Velora profitable or just growing?", "SUMIF, IF verdict, Bar Chart"),
        (7, "Revenue_Analysis", "24m trend, MoM/YoY %, Volume vs AOV decomposition", "Why is revenue growing +32%?", "SUMIF, Decomposition, Line Chart"),
        (8, "Product_Profitability", "36-SKU ranking, Pareto 80/20, Action flags", "Q2 & Q12: Promote / Fix / Discontinue?", "RANK, running SUM, nested IF, Pareto Chart"),
        (9, "Customer_Analysis", "New vs returning & 6 RFM segments (40k cust)", "Repeat & retention health", "SUMIF, Bar Chart"),
        (10, "Marketing_Analysis", "ROAS vs POAS, CAC, Repeat %, Attribution caveat", "Q3, Q4, Q10: Is Meta profitable?", "IFERROR, Grouped Bar Chart"),
        (11, "Discount_Analysis", "Discount band vs CLV & repeat (mature cohorts)", "Q8: Are discount buyers worse?", "SUMPRODUCT, Bar Chart"),
        (12, "Geography_Analysis", "28 cities: Rev, COD %, RTO %, Ship/ord, CM3 %", "Q7: High-rev, low-margin cities?", "ColorScale, IF flags, Bar Chart"),
        (13, "Break_Even", "Fixed/var/CM3 per order & BEP curve", "Orders needed to break even?", "Live Y1/Y2/24m + Line Chart"),
        (14, "Scenario_Model", "Interactive levers, 5×5 sensitivity, 6 scenarios", "Q9 & Q10: What if ship +10%?", "Editable inputs + sensitivity grid"),
        (15, "Checks", "16 reconciliation checks + manual Pivot guide", "Do Excel & data/raw match?", "ABS diff <= tol PASS/FAIL"),
    ]
    for i, row in enumerate(guide):
        rr = 17 + i
        for cc, val in enumerate(row, 1):
            c = ws_readme.cell(rr, cc, val); c.border = thin_border
            c.font = F_BOLD if cc == 2 else F_BODY
            if i % 2: c.fill = FILL_ZEBRA
    auto_width(ws_readme, {1: 6, 2: 24, 3: 42, 4: 34, 5: 30})

    wb.save(OUT_PATH)
    print(f"Saved Excel workbook: {OUT_PATH} ({OUT_PATH.stat().st_size/1024:.1f} KB)")
    return d


def verify_shadow_math(d: dict):
    """Verify exact Python shadow values match Raw_Segments Controls to ₹0.00."""
    mc = d["m_ch"]
    sku = d["sku"]
    city = d["city"]
    acq_ch = d["acq_ch"]
    ctrl = d["controls"]
    opx_tot = d["opx_m"]["fixed_cost"].sum()

    mc_net = ((mc["gross_rev"] - mc["gst"]) - (mc["ret_rev_ex_gst"] + mc["rto_rev_ex_gst"])).sum()
    mc_cogs = (mc["cogs_gross"] - mc["rto_cogs_rec"] - mc["resal_ret_cogs"]).sum()
    mc_cm2 = mc_net - mc_cogs - (mc["channel_fee"] + mc["ship_fwd"] + mc["ship_rev"] + mc["packaging"] + mc["pg_fee"]).sum()
    mc_cm3 = mc_cm2 - mc["mkt_spend"].sum()
    sku_cm3 = (sku["net_rev"] - sku["net_cogs"] - sku["ch_fee"] - sku["ship_tot"] - sku["pkg_pg"] - sku["alloc_mkt"]).sum()
    city_cm3 = (city["net_rev"] - city["net_cogs"] - city["ch_fee"] - city["ship_fwd"] - city["ship_rev"] - city["pkg_pg"] - city["alloc_mkt"]).sum()

    print("\n=== SHADOW RECONCILIATION AUDIT (vs data/raw Control Totals) ===")
    checks = [
        ("KPI_Calc Net Rev", mc_net, ctrl["Total Realised Net Revenue (INR)"]),
        ("KPI_Calc CM2", mc_cm2, ctrl["Total Pre-Mktg CM2 (INR)"]),
        ("KPI_Calc CM3", mc_cm3, ctrl["Total Contribution Profit CM3 (INR)"]),
        ("Product_Prof CM3", sku_cm3, ctrl["Total Contribution Profit CM3 (INR)"]),
        ("Geography CM3", city_cm3, ctrl["Total Contribution Profit CM3 (INR)"]),
        ("Mkt Spend", acq_ch["spend"].sum(), ctrl["Total Marketing Spend (INR)"]),
        ("Op Profit", mc_cm3 - opx_tot, ctrl["Total Operating Profit (INR)"]),
    ]
    for name, a, b in checks:
        diff = a - b
        status = "PASS" if abs(diff) < 1.0 else "FAIL"
        print(f"  {name:20s}: Excel={a:>14,.2f} | Raw={b:>14,.2f} | Diff={diff:>8,.2f} [{status}]")

    # Print key findings for walkthrough & checkpoint
    print("\n=== SCENARIO SHADOW NUMBERS (24m Base) ===")
    base_gmv = mc["gmv"].sum()
    base_op = mc_cm3 - opx_tot
    ship_fwd = mc["ship_fwd"].sum()
    ship_rev = mc["ship_rev"].sum()
    rto_rev = mc["rto_rev_ex_gst"].sum()
    rto_rec = mc["rto_cogs_rec"].sum()
    poas_g = acq_ch.loc[acq_ch["channel"] == "Google", "cohort_cm2"].values[0] / acq_ch.loc[acq_ch["channel"] == "Google", "spend"].values[0]
    poas_m = acq_ch.loc[acq_ch["channel"] == "Meta", "cohort_cm2"].values[0] / acq_ch.loc[acq_ch["channel"] == "Meta", "spend"].values[0]
    print(f"  Base Op Profit: ₹{base_op/1e5:+.2f}L | CM3: ₹{mc_cm3/1e5:.2f}L")
    print(f"  A. Shipping +10%: Op = ₹{(base_op - 0.10*(ship_fwd+ship_rev))/1e5:+.2f}L (Δ ₹{-0.10*(ship_fwd+ship_rev)/1e5:+.2f}L)")
    shift_gain = 1500000 * (poas_g - poas_m) * 0.70
    print(f"  B. Shift ₹15L Meta->Google (70% eff): Op = ₹{(base_op + shift_gain)/1e5:+.2f}L (Δ ₹{shift_gain/1e5:+.2f}L)")
    disc_gain = (base_gmv * 0.03) / 1.18
    print(f"  C. Discount Cap -3pp: Op = ₹{(base_op + disc_gain)/1e5:+.2f}L (Δ ₹{disc_gain/1e5:+.2f}L)")
    rto_gain = rto_rev * 0.25 - rto_rec * 0.25 + ship_rev * 0.5 * 0.25
    print(f"  D. RTO -25%: Op = ₹{(base_op + rto_gain)/1e5:+.2f}L (Δ ₹{rto_gain/1e5:+.2f}L)")
    comb = shift_gain + disc_gain + rto_gain
    print(f"  E. Combined (B+C+D): Op = ₹{(base_op + comb)/1e5:+.2f}L (Δ ₹{comb/1e5:+.2f}L)")


if __name__ == "__main__":
    data = prepare_extracts()
    build_workbook(data)
    verify_shadow_math(data)
