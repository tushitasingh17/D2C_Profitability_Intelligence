"""
Velora Beauty — Leakage-Safe ML Feature Builder (Module 7)
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.

Constructs customer-level modelling table strictly honoring
docs/10_ml_problem_definition.md:
  - Eligible cohorts: acquisition_date <= 2026-05-04 (full 210-day observation)
  - Features window:  Day 0..30 after acquisition_date
  - Target window:    Day 31..210 after acquisition_date (future_cm2_d31_210)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))
import utils  # noqa: E402

ELIGIBLE_MAX_ACQ = "2026-05-04"
TRAIN_END = "2025-11-30"
VAL_END = "2026-02-15"

CAT_COLS = [
    "acquisition_channel",
    "acquisition_sales_channel",
    "city_tier",
    "age_group",
    "gender",
]

NUM_COLS = [
    "is_discount_led_camp",
    "acq_month_sin",
    "acq_month_cos",
    "is_festive_acq",
    "is_email_opted_in",
    "o1_gmv",
    "o1_gross_rev",
    "o1_net_rev",
    "o1_units",
    "o1_n_skus",
    "o1_discount_pct",
    "o1_payment_is_cod",
    "o1_cm2",
    "o1_cm2_margin_pct",
    "o1_has_serum",
    "o1_has_sunscreen",
    "o1_has_moisturizer",
    "o1_has_cleanser",
    "o1_has_toner",
    "o1_is_rto",
    "o1_is_returned_d30",
    "o1_was_late_d30",
    "early_orders_d0_30",
    "early_cm2_d0_30",
    "has_2nd_order_d30",
    "days_to_2nd_order_d30",
    "early_discount_pct",
]


def build_ml_dataset() -> tuple[pd.DataFrame, dict]:
    tables = utils.load_tables("processed")
    op = utils.build_order_profitability(tables)
    acq = tables["customer_acquisition"].copy()
    cust = tables["customers"]
    camp = tables["marketing_campaigns"]
    oi = tables["order_items"]
    prod = tables["products"]
    rt = tables["returns"]
    dl = tables["deliveries"]

    # Eligible customers with full 210-day post-acquisition window
    elig = acq[acq["acquisition_date"] <= ELIGIBLE_MAX_ACQ].copy()
    elig = elig.merge(
        cust[["customer_id", "city_tier", "age_group", "gender", "is_email_opted_in"]],
        on="customer_id", how="left",
    ).merge(
        camp[["campaign_id", "is_discount_led"]].rename(columns={"is_discount_led": "is_discount_led_camp"}),
        on="campaign_id", how="left",
    )
    elig["is_discount_led_camp"] = elig["is_discount_led_camp"].fillna(0).astype(int)
    elig["acq_dt"] = pd.to_datetime(elig["acquisition_date"])
    elig["t_pred"] = elig["acq_dt"] + pd.Timedelta(days=30)

    # Calendar / festive encodings (known Day 0)
    m = elig["acq_dt"].dt.month
    elig["acq_month_sin"] = np.sin(2 * np.pi * m / 12.0)
    elig["acq_month_cos"] = np.cos(2 * np.pi * m / 12.0)
    elig["is_festive_acq"] = m.isin([8, 10, 11]).astype(int)

    # Order 1 features (strictly event <= Day 30)
    o1_ids = set(elig["first_order_id"])
    oi_o1 = oi[oi["order_id"].isin(o1_ids)].merge(prod[["product_id", "category"]], on="product_id", how="left")
    cat_mix = oi_o1.groupby("order_id").agg(
        o1_n_skus=("product_id", "nunique"),
        o1_has_serum=("category", lambda s: int((s == "Serums").any())),
        o1_has_sunscreen=("category", lambda s: int((s == "Sunscreens").any())),
        o1_has_moisturizer=("category", lambda s: int((s == "Moisturizers").any())),
        o1_has_cleanser=("category", lambda s: int((s == "Cleansers").any())),
        o1_has_toner=("category", lambda s: int((s == "Toners").any())),
    ).reset_index()

    # Returns strictly within Day 30 of acquisition
    rt_d = rt.merge(elig[["first_order_id", "t_pred"]], left_on="order_id", right_on="first_order_id", how="inner")
    rt_d30 = rt_d[pd.to_datetime(rt_d["return_request_date"]) <= rt_d["t_pred"]]
    ret_d30_ids = set(rt_d30.loc[rt_d30["return_status"] == "Refunded", "order_id"])

    # Late delivery known by Day 30
    dl_d = dl.merge(elig[["first_order_id", "t_pred"]], left_on="order_id", right_on="first_order_id", how="inner")
    dl_d30 = dl_d[
        dl_d["actual_delivery_date"].notna()
        & (pd.to_datetime(dl_d["actual_delivery_date"]) <= dl_d["t_pred"])
        & (dl_d["is_late"] == 1)
    ]
    late_d30_ids = set(dl_d30["order_id"])

    o1_op = op[op["order_id"].isin(o1_ids)][[
        "order_id", "gmv", "discount_amount", "gross_revenue", "placed_net_rev",
        "units", "payment_group", "delivery_status", "cm2",
    ]].copy()
    o1_op["o1_discount_pct"] = np.where(o1_op["gmv"] > 0, o1_op["discount_amount"] / o1_op["gmv"], 0.0)
    o1_op["o1_payment_is_cod"] = (o1_op["payment_group"] == "COD").astype(int)
    o1_op["o1_is_rto"] = (o1_op["delivery_status"] == "RTO").astype(int)
    o1_op["o1_is_returned_d30"] = o1_op["order_id"].isin(ret_d30_ids).astype(int)
    o1_op["o1_was_late_d30"] = o1_op["order_id"].isin(late_d30_ids).astype(int)
    o1_op["o1_cm2_margin_pct"] = np.where(o1_op["placed_net_rev"] > 0, o1_op["cm2"] / o1_op["placed_net_rev"], 0.0)
    o1_op = o1_op.rename(columns={
        "gmv": "o1_gmv", "gross_revenue": "o1_gross_rev", "placed_net_rev": "o1_net_rev",
        "units": "o1_units", "cm2": "o1_cm2",
    })

    # All placed orders for eligible customers with exact day offset
    op_e = op.merge(elig[["customer_id", "acq_dt"]], on="customer_id", how="inner")
    op_e["day_offset"] = (pd.to_datetime(op_e["order_date"]) - op_e["acq_dt"]).dt.days

    # Early window: strictly 0..30 days
    early = op_e[(op_e["day_offset"] >= 0) & (op_e["day_offset"] <= 30)].sort_values(["customer_id", "day_offset", "order_id"])
    early_agg = early.groupby("customer_id", as_index=False).agg(
        early_orders_d0_30=("order_id", "count"),
        early_cm2_d0_30=("cm2", "sum"),
        early_gmv=("gmv", "sum"),
        early_disc=("discount_amount", "sum"),
    )
    early_agg["early_discount_pct"] = np.where(early_agg["early_gmv"] > 0, early_agg["early_disc"] / early_agg["early_gmv"], 0.0)
    early_agg["has_2nd_order_d30"] = (early_agg["early_orders_d0_30"] >= 2).astype(int)

    # Days to 2nd order (only if <= Day 30; else sentinel -1)
    early_2nd = early.groupby("customer_id").nth(1).reset_index()[["customer_id", "day_offset"]].rename(columns={"day_offset": "days_to_2nd_order_d30"})
    early_agg = early_agg.merge(early_2nd, on="customer_id", how="left")
    early_agg["days_to_2nd_order_d30"] = early_agg["days_to_2nd_order_d30"].fillna(-1).astype(int)

    # Target window: strictly 31..210 days (ZERO overlap!)
    fut = op_e[(op_e["day_offset"] >= 31) & (op_e["day_offset"] <= 210)]
    fut_agg = fut.groupby("customer_id", as_index=False).agg(
        future_orders_d31_210=("order_id", "count"),
        future_cm2_d31_210=("cm2", "sum"),
    )

    df = (
        elig.merge(o1_op[["order_id", "o1_gmv", "o1_gross_rev", "o1_net_rev", "o1_units", "o1_discount_pct",
                          "o1_payment_is_cod", "o1_cm2", "o1_cm2_margin_pct", "o1_is_rto",
                          "o1_is_returned_d30", "o1_was_late_d30"]],
                   left_on="first_order_id", right_on="order_id", how="left")
        .merge(cat_mix, left_on="first_order_id", right_on="order_id", how="left", suffixes=("", "_cm"))
        .merge(early_agg[["customer_id", "early_orders_d0_30", "early_cm2_d0_30", "has_2nd_order_d30", "days_to_2nd_order_d30", "early_discount_pct"]],
               on="customer_id", how="left")
        .merge(fut_agg, on="customer_id", how="left")
    )
    df["future_orders_d31_210"] = df["future_orders_d31_210"].fillna(0).astype(int)
    df["future_cm2_d31_210"] = df["future_cm2_d31_210"].fillna(0.0)

    # Time-based split label
    df["split"] = np.where(
        df["acquisition_date"] <= TRAIN_END, "train",
        np.where(df["acquisition_date"] <= VAL_END, "val", "test"),
    )

    # High-value threshold fit STRICTLY on Train!
    p80_train = float(df.loc[df["split"] == "train", "future_cm2_d31_210"].quantile(0.80))
    df["is_high_value"] = (df["future_cm2_d31_210"] >= p80_train).astype(int)

    # Leakage verification metadata
    checks = {
        "n_eligible": int(len(df)),
        "max_acq_date": str(df["acquisition_date"].max()),
        "max_feature_day_offset": int(early["day_offset"].max()),
        "min_target_day_offset": int(fut["day_offset"].min()),
        "max_target_day_offset": int(fut["day_offset"].max()),
        "train_max_acq": str(df.loc[df["split"] == "train", "acquisition_date"].max()),
        "val_min_acq": str(df.loc[df["split"] == "val", "acquisition_date"].min()),
        "val_max_acq": str(df.loc[df["split"] == "val", "acquisition_date"].max()),
        "test_min_acq": str(df.loc[df["split"] == "test", "acquisition_date"].min()),
        "p80_train_threshold": round(p80_train, 2),
        "split_counts": df["split"].value_counts().to_dict(),
    }
    assert checks["max_feature_day_offset"] <= 30
    assert checks["min_target_day_offset"] >= 31
    assert checks["max_target_day_offset"] <= 210
    assert checks["train_max_acq"] < checks["val_min_acq"]
    assert checks["val_max_acq"] < checks["test_min_acq"]

    keep = ["customer_id", "acquisition_date", "split", "attributed_cac"] + CAT_COLS + NUM_COLS + [
        "future_orders_d31_210", "future_cm2_d31_210", "is_high_value"
    ]
    return df[keep].reset_index(drop=True), checks
