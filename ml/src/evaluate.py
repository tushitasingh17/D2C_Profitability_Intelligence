"""
Velora Beauty — ML Evaluation Metrics & Decile Lift Utilities (Module 7)
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, roc_auc_score


def regression_metrics(y_true, y_pred, name: str = "", y_binary=None) -> dict:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mae = float(mean_absolute_error(y_true, y_pred))
    r2 = float(r2_score(y_true, y_pred))
    # Guard constant baseline predictions where Spearman is undefined
    if np.std(y_pred) < 1e-12:
        sp = 0.0
        auc = 0.50
        top20_share = 20.0
        top20_prec = float(np.mean(y_binary) * 100) if y_binary is not None else np.nan
    else:
        sp = float(spearmanr(y_true, y_pred).statistic)
        auc = float(roc_auc_score(y_binary, y_pred)) if y_binary is not None else np.nan
        order = np.argsort(-y_pred)
        k = int(round(0.20 * len(y_true)))
        top20_share = float(y_true[order[:k]].sum() / y_true.sum() * 100) if y_true.sum() != 0 else 0.0
        top20_prec = float(np.asarray(y_binary)[order[:k]].mean() * 100) if y_binary is not None else np.nan
    return {
        "model": name,
        "MAE (₹)": round(mae, 2),
        "RMSE (₹)": round(rmse, 2),
        "R2": round(r2, 4),
        "Spearman": round(sp, 4),
        "ROC-AUC (HV)": round(auc, 4) if not np.isnan(auc) else np.nan,
        "Top20% Profit Share %": round(top20_share, 1),
        "Top20% Precision %": round(top20_prec, 1) if not np.isnan(top20_prec) else np.nan,
    }


def decile_lift_table(y_true, y_pred) -> pd.DataFrame:
    df = pd.DataFrame({"y_true": np.asarray(y_true, dtype=float), "y_pred": np.asarray(y_pred, dtype=float)})
    # Rank tie-safe deciles (10 = highest predicted value)
    df["rank_pct"] = df["y_pred"].rank(method="first", ascending=True) / len(df)
    df["decile"] = np.ceil(df["rank_pct"] * 10).astype(int).clip(1, 10)
    tot = df["y_true"].sum()
    out = df.groupby("decile", as_index=False).agg(
        n=("y_true", "count"),
        pred_mean=("y_pred", "mean"),
        actual_mean=("y_true", "mean"),
        actual_sum=("y_true", "sum"),
    )
    out["profit_share_pct"] = out["actual_sum"] / tot * 100 if tot != 0 else 0.0
    out["lift_vs_avg"] = out["actual_mean"] / df["y_true"].mean() if df["y_true"].mean() != 0 else 0.0
    return out.sort_values("decile", ascending=False).reset_index(drop=True)
