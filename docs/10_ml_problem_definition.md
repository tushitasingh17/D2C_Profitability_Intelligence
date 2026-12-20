# ML Problem Definition — Predicting Future Customer Contribution Profit (Module 7)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Formal specification written *before* coding any model. Mirrors `docs/02_kpi_definitions.md` (`CM2` basis) and enforces strict temporal leakage prevention.

---

## 1. Business Decision Supported

**Question 11:** *"Which newly acquired customers are likely to become high-value?"*

At **Day 30** after a customer's first order, marketing & CRM teams decide:
- **Who deserves retention spend / VIP onboarding / replenishment bundles** (top predicted deciles), and
- **Who should receive only low-cost automated reminders** (bottom predicted deciles, avoiding throwing paid retargeting ₹ at one-and-done bargain buyers).

---

## 2. Exact Target & Prediction Point

| Element | Definition | Rationale |
|---|---|---|
| **Entity / Grain** | 1 row per newly acquired customer (`customer_id`) | Actionable CRM/marketing decision unit |
| **Prediction Point (`t_pred`)** | **`acquisition_date + 30 days`** (end of Day 30) | Captures Order 1 outcome (delivery, RTO, early return) + any fast Day-30 reorder while still early enough to intervene before the ~49-day median replenishment peak! |
| **Primary Regression Target** | **`future_cm2_d31_210`**: Sum of pre-marketing Contribution Profit (**CM2**, ₹) across all placed orders with `31 <= (order_date − acquisition_date) <= 210` (next **180 days**) | Predicts **margin** (not raw revenue, which rewards heavy discounting) and excludes allocated ad spend (`CM3`) so future CRM budget decisions aren't circular. `0.00` if no orders occur in Days 31–210. |
| **Secondary Classification Label** | **`is_high_value`**: `1` if `future_cm2_d31_210 >= P80_train` (top 20% **threshold fit strictly on Train**!), else `0` | Lets marketing rank/prioritise a crisp "Top-20% High-Value" audience and evaluate Precision@Top20%, Recall, and ROC-AUC. |
| **Eligible Cohort Window** | `acquisition_date <= 2026-05-04` (`2026-05-04 + 210d = 2026-11-30`) | **Zero right-censoring** — every customer has a full observed 180-day target window. |

---

## 3. Time-Based Data Split (No Random Split!)

| Split | `acquisition_date` Range | Purpose | Why Not Random Split? |
|---|---|---|---|
| **Train** | `2024-12-01` – `2025-11-30` (12 months) | Fit transformers, `P80_train`, models, CV | Covers full annual Indian seasonal cycle (winter, summer SPF, Diwali 2025). |
| **Validation** | `2025-12-01` – `2026-02-15` (~2.5 months) | Compare algorithms & tune light hyperparameters | Tests forward generalisation into Year 2 (higher CAC & discount regime). |
| **Test (Held-Out)** | `2026-02-16` – `2026-05-04` (~2.6 months) | Final unbiased report vs baselines (**touched once!**) | Mimics scoring Velora's newest mature cohorts — random splits leak Year-2 CAC/promo regimes into Train! |

*Honesty note on partial target overlap:* In strict real-time production, Train targets ending in early 2026 would not yet be observed when scoring a Feb 2026 cohort. This cohort-date split guards against feature/regime leakage cleanly for offline evaluation; we flag the 180-day label-latency caveat explicitly in `docs/11_ml_report.md`!

---

## 4. Candidate Features (All Strictly Known at `t_pred = acq_date + 30d`)

| Group | Features | Timing Guard |
|---|---|---|
| **Acquisition & Context** | `acquisition_channel`, `acquisition_sales_channel`, `is_discount_led_camp`, `acq_month_sin`, `acq_month_cos`, `is_festive_acq` | Known on Day 0 |
| **Customer Profile** | `city_tier`, `age_group`, `gender`, `is_email_opted_in` *(note: `'Unknown'` preserved as valid category)* | Known on Day 0 |
| **Order 1 Economics** | `o1_gmv`, `o1_gross_rev`, `o1_net_rev`, `o1_units`, `o1_n_skus`, `o1_discount_pct`, `o1_payment_is_cod`, `o1_cm2`, `o1_cm2_margin_pct` | Known on Day 0 *(return-adjusted strictly for events `<= Day 30`)* |
| **Order 1 Basket Mix** | `o1_has_serum`, `o1_has_sunscreen`, `o1_has_moisturizer`, `o1_has_cleanser`, `o1_has_toner` | Known on Day 0 |
| **Early Experience (`<= D30`)** | `o1_is_rto`, `o1_is_returned_d30`, `o1_was_late_d30` | Strictly filtered `event_date <= acq_date + 30d`! |
| **Early Repeat (`D0–D30`)** | `early_orders_d0_30`, `early_cm2_d0_30`, `has_2nd_order_d30`, `days_to_2nd_order_d30` (`-1` sentinel if none; accompanied by `has_2nd_order_d30`) | Strictly filtered `0 <= (order_date − acq_date) <= 30`! |

*(Excluded explicitly: `customer_id`, `historical_net_clv`, `lifetime_cm2`, `total_orders`, `rfm_segment`, `is_churned_90d`, `is_repeat_180d`, and `P80_test` — all leak future info!)*

---

## 5. Leakage Verification Checklist (Verified by Code in `01_feature_engineering.ipynb`)

- [x] Every order used in feature engineering satisfies `0 <= (order_date - acquisition_date) <= 30`.
- [x] Every return used in `o1_is_returned_d30` satisfies `return_request_date <= acquisition_date + 30`.
- [x] Every order used in the target satisfies `31 <= (order_date - acquisition_date) <= 210` (zero overlap with features!).
- [x] `OneHotEncoder`, imputers, scalers, and `P80_train` high-value cutoff are fit **ONLY on Train** via scikit-learn `Pipeline`.
- [x] Zero post-Day-30 summary columns (`lifetime_cm2`, RFM, cohort stats) enter `X`.
- [x] Target-date completeness check: `max(acquisition_date) <= 2026-05-04`.
- [x] Exact `acquisition_date` separation: `max(Train) < min(Val) <= max(Val) < min(Test)`.

---

## 6. Evaluation Metrics & Baselines

- **Regression:** `MAE` (₹ error — intuitive for finance), `RMSE` (penalises big high-value misses), `R²` (variance explained), **Spearman rank correlation** (ranking quality!).
- **Business Ranking / Lift:** **Decile Lift Chart** — sort Test customers into 10 deciles by predicted `future_cm2_d31_210` and measure *actual* mean `future_cm2_d31_210` and **share of total future profit captured by Top 20% (Top 2 deciles)**.
- **Classification companion (`is_high_value`):** `ROC-AUC`, `Precision@Top20%`, `Recall@Top20%`.
- **Mandatory Baselines (all evaluated on identical Test set):**
  1. **Mean Baseline:** Predict Train global mean for everyone.
  2. **Segment-Average Baseline:** Lookup mean by `(acquisition_channel, city_tier)` (fit on Train).
  3. **Rule-Based Heuristic:** High-value if `has_2nd_order_d30 == 1` OR (`Prepaid` & `o1_discount_pct < 0.20` & `o1_has_serum == 1`).
  4. **Simple Linear Baseline:** OLS / unregularised Linear Regression on core 5 features (`channel`, `tier`, `o1_discount_pct`, `o1_payment_is_cod`, `has_2nd_order_d30`).
