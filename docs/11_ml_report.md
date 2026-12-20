# ML Evaluation Report — Future Customer Contribution Profit (Module 7)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Fictional Indian D2C brand *Velora Beauty* (`SEED = 42`, window `2024-12-01` to `2026-11-30`). Companion to [10_ml_problem_definition.md](10_ml_problem_definition.md) and notebooks `ml/notebooks/01`–`04`.

---

## 1. Problem & Data Summary

- **Objective:** At **Day 30** after a customer's first order (`t_pred = acq_date + 30d`), predict **`future_cm2_d31_210`** (pre-marketing Contribution Profit CM2 over the next **180 days**, Days 31–210) and companion binary label **`is_high_value`** (`>= P80_train = ₹771.06`, fit strictly on Train).
- **Eligible Dataset (`ml/data/ml_customer_dataset.csv`, 26,658 customers, `<= 2026-05-04`):**
  - **Train (`2024-12-01`–`2025-11-30`):** `18,448` customers (`56.7%` zero target, mean `₹382.3`)
  - **Validation (`2025-12-01`–`2026-02-15`):** `3,969` customers (`58.0%` zero, mean `₹361.2`)
  - **Test (`2026-02-16`–`2026-05-04`, held out once):** `4,241` customers (`59.9%` zero, mean `₹302.1`, HV% `16.2%`)
- **Zero-leakage checks passed:** `max_feature_day_offset = 30`, `min_target_day_offset = 31`, `max_target_day_offset = 210`, strict date separation across splits, preprocessing inside `sklearn.pipeline.Pipeline`.

---

## 2. Final Held-Out Test Comparison (`n = 4,241`)

| Model | MAE (₹) | RMSE (₹) | R² | Spearman | ROC-AUC (HV) | Top 20% Profit Share % | Top 20% Precision % |
|---|---:|---:|---:|---:|---:|---:|---:|
| B1: Global Mean | ₹474.82 | ₹624.05 | -0.0168 | 0.0000 | 0.5000 | 20.0% | 16.2% |
| B3: Rule Heuristic | ₹456.09 | ₹616.11 | 0.0089 | 0.2005 | 0.5968 | 30.9% | 25.1% |
| B2: Segment Avg (Ch × Tier) | ₹430.35 | ₹599.48 | 0.0617 | 0.2666 | 0.6872 | 38.8% | 31.1% |
| B4: Simple Linear (5 feat) | ₹418.62 | ₹593.97 | 0.0789 | 0.3165 | 0.7092 | 40.7% | 32.7% |
| M1: Ridge (All Day-30 feat) | ₹426.33 | ₹592.81 | 0.0825 | **0.3362** | 0.7251 | **42.1%** | **35.0%** |
| M2: Lasso (All Day-30 feat) | ₹426.15 | ₹592.35 | 0.0839 | **0.3364** | **0.7252** | 41.5% | 34.4% |
| M3: Random Forest | **₹414.96** | ₹591.25 | 0.0873 | 0.3183 | 0.7145 | 41.3% | 33.3% |
| **M4: HistGradientBoosting *(Val Champion)*** | ₹418.10 | **₹588.38** | **0.0961** | 0.3331 | 0.7229 | 41.9% | 34.1% |

---

## 3. Decile Lift & Calibration (`M4_HistGBR` on Test)

- **D10 (Top 10%):** Actual mean **`₹714`** (`2.36×` lift vs Test mean `₹302`; `23.7%` of total future profit!).
- **D9:** **`₹553`** (`1.83×` lift; `18.3%`).
- **D1 (Bottom 10%):** **`₹64`** (`0.21×` lift; `2.1%` — **11.2× separation D10 vs D1**!).
- **Calibration Drift Finding:** Across *every* channel, `M4_HistGBR` **over-predicted Test by `+₹43` to `+₹73`** (`Google +₹48`, `Meta +₹65`, `Influencers +₹73`, `Affiliates +₹43`, `Organic +₹73`) because Year-2 cohorts face steeper discounts and higher Q-Comm fee drag than Year-1 Train cohorts (`mean ₹382 → ₹302`). **Lesson:** time-based splits expose real drift that random splits completely hide!

---

## 4. Top 5 Drivers (Permutation Importance — Test RMSE Increase)

1. **`acquisition_channel`** (`+₹26.5` RMSE) — Google & Organic buyers out-earn Meta & Affiliates dramatically.
2. **`early_discount_pct`** (`+₹9.2`) — Heavy early promo buyers rarely repeat profitably.
3. **`city_tier`** (`+₹5.4`) — Tier-1 metros carry lower RTO/freight and stronger repeat.
4. **`early_cm2_d0_30`** (`+₹4.8`) — Early margin realised in first 30 days signals basket quality & no bad return/RTO.
5. **`o1_cm2_margin_pct`** (`+₹3.3`) — Product-margin mix of Order 1 (serums vs low-margin promo items), followed by `o1_payment_is_cod` (`+₹2.6`) and `o1_discount_pct` (`+₹2.5`).

---

## 5. Honest Verdict: "Is ML Worth It Here?"

- On `4,241` Test customers (Top 20% = `848` targeted):
  - **Segment Avg (`B2`):** captures `₹4.97 L` (`38.8%` of future CM2).
  - **Rule Heuristic (`B3`):** captures `₹3.96 L` (`30.9%`).
  - **Champion ML (`M4_HistGBR`):** captures **`₹5.37 L` (`41.9%`, `+₹0.39 L` vs `B2`)**.
  - **Surprise:** Simple **Ridge (`M1`)** actually edged `HistGBR` on Top-20% Profit Share (`42.1%`) and Precision (`35.0%`) while being trivially explainable!
- **Recommendation:** Deploy **Ridge or shallow HistGBR purely for CRM decile triage** (NOT individual rupee budgeting, since `MAE ≈ ₹418`!). Keep it paired with **holdout/uplift A/B testing** — high predicted LTV does *not* prove a coupon causes incremental reorder.

---

## 6. Caveats & Real-World Production Plan

- **Synthetic data:** Planted patterns make signal cleaner than noisy real clickstream data, though individual `LogNormal` customer noise kept `R² ≈ 0.10` realistic!
- **180-day label latency:** In live deployment, Train cohorts must finish their 210-day window before training (use a shorter 90-day target proxy or survival/BG-NBD models for faster feedback).
- **Monitoring:** Track monthly **prediction bias (`pred − actual`)**, **PSI (Population Stability Index)** on `acquisition_channel` & `early_discount_pct`, and **D10/D1 lift** once cohorts mature. Re-calibrate intercept / retrain quarterly.
- **No direct automated exclusions:** Never refuse service to low-score buyers; simply route them to low-cost email/WhatsApp flows rather than costly paid retargeting.
