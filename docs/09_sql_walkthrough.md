# SQL Business Data Analysis Walkthrough (Module 5)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Complete guide to Velora Beauty's **MySQL 8.0+** database layer (`sql/`), analytical views, `q01`–`q12` business-question queries, reconciliation checks, and portable SQLite verification mirror (`data/velora_bi.db`).

---

## 1. Engine & Verification Note (Honesty Rule)

- **Primary SQL Dialect:** **MySQL 8.0+** (`sql/schema.sql`, `sql/00_create_and_load.sql`, `sql/views/01_analytical_views.sql`, `sql/queries/*.sql`, `sql/99_reconciliation.sql`) per `D-002`.
- **Loading into MySQL 8.0:**
  - Option A (Workbench): Clean CSVs are already exported in `data/processed/clean_for_mysql/`. Run `sql/schema.sql`, then update `<REPO_ROOT>` in `sql/00_create_and_load.sql` and execute.
  - Option B (Python): Install `pymysql` (`pip install pymysql`) and run `python python/load_mysql.py --mysql` (prompts securely for password or reads env vars; never commit passwords!).
- **Live Verification Executed:** Because Python MySQL drivers (`pymysql` / `mysql-connector-python`) and server credentials were not configured in this environment, `python/load_mysql.py --verify-sqlite` built a faithful SQLite 3.53 mirror (`data/velora_bi.db`, `61 MB`, identical 12 tables and row counts) and executed all 6 views, `sql/99_reconciliation.sql`, and `q01`–`q12`. **11 / 11 reconciliation checks passed with `₹0.00` diff!**

---

## 2. Analytical Views (`sql/views/01_analytical_views.sql`)

| View Name | Grain | Purpose |
|---|---|---|
| `v_order_profitability` | 1 row per placed order (`76,188`) | Order P&L bridge incl. D-006 window-function marketing allocation |
| `v_sku_profitability` | 1 row per SKU (`36`) | Full CM3 P&L reconciled 100% incl. goodwill refunds, stockouts, expiry, pump defects |
| `v_customer_ltv` | 1 row per acquired customer (`40,000`) | Historical Realised Net CLV (`SUM(CM2) - attributed_cac`), 180d repeat & 90d churn flags |
| `v_channel_performance` | 1 row per channel (`5`) | Platform ROAS vs DB Attr ROAS vs Order-1 POAS vs Cohort POAS |
| `v_city_performance` | 1 row per clean city (`28`) | Revenue, COD %, RTO %, Return %, Freight/Order, CM3 % |
| `v_monthly_pnl` | 1 row per calendar month (`24`) | Monthly P&L bridge incl. `discount_amount`, fixed costs & Operating Profit |

---

## 3. Query Repository Index (`sql/queries/`)

| File | Level / Question | SQL Techniques Highlighted |
|---|---|---|
| `beginner_queries.sql` | B1–B5: Totals, channel mix, monthly trend, payment mix, catalogue GM | `WHERE`, `GROUP BY`, `CASE`, `OVER ()` share % |
| `intermediate_queries.sql` | I1–I5: Category CM3, Tier×Pay RTO, return reasons, half-yr CAC, late SLA | Multi-table joins, separate CTEs, conditional aggregation |
| `advanced_queries.sql` | A1–A5: P&L waterfall, MoM + rolling 3m, order gaps, cohort matrix, value deciles | `UNION ALL`, `LAG`, `ROWS BETWEEN`, `ROW_NUMBER`, `DATEDIFF`, `NTILE(10)` |
| `q01_revenue_vs_profit.sql` | Q1: Rev +32% YoY vs CM3 decline | Year 1 vs Year 2 margin-driver decomposition |
| `q02_sku_pareto.sql` | Q2: ~20% SKUs driving most CM3 | Running `SUM()` window Pareto |
| `q03_channel_repeat.sql` | Q3: Repeat rate by acquisition channel | Right-censoring guard (`is_mature_180d = 1`) |
| `q04_meta_profitability.sql` | Q4: Is Meta profitable after all costs? | Platform ROAS vs POAS + attribution caveat |
| `q05_cohort_ltv.sql` | Q5: Highest long-term-value cohorts | Cohort LTV:CAC ratio & Meta mix |
| `q06_market_basket.sql` | Q6: Frequently bought together | Self-join (`a.product_id < b.product_id`), Support, Confidence, **Lift** |
| `q07_city_margins.sql` | Q7: High-revenue, low-margin cities | `ROW_NUMBER()` Top-15 revenue filter sorted by CM3 % |
| `q08_discount_vs_fullprice.sql` | Q8: Discount-led vs full-price customers | First-order discount band vs repeat & Net CLV |
| `q09_shipping_plus_10.sql` | Q9: Shipping cost +10% impact | What-if column math across Channel × City Tier |
| `q10_marketing_shift.sql` | Q10: Shift ₹15L Meta → Google | POAS delta × 70% diminishing-returns factor |
| `q11_high_value_signals.sql` | Q11: Early Day-0..30 high-value signals | Leakage-safe Day 0..30 features vs Day 31..210 target |
| `q12_sku_action_matrix.sql` | Q12: Promote / Improve / Reprice / Discontinue | **Rate-based** defect rule (`>= 1.2%` of delivered units!) |

---

## 4. Common SQL Pitfalls Avoided (Interview Gold!)

1. **Orders × Order_Items × Returns Cartesian fan-out:** Joining `order_items` and `returns` both on `order_id` multiplies fees and revenue! Solution: pre-aggregate child tables in CTEs (`oi_agg`, `ret_agg`, `pg_agg`) **before** joining to `orders`, and join SKU returns strictly on `order_item_id`.
2. **Joining `marketing_spend` directly to `orders` on `campaign_id`:** Creates a massive daily × orders explosion. Solution: aggregate spend at `(ym, sales_channel)` and allocate via `SUM(gross_revenue) OVER (PARTITION BY ym, sales_channel)`.
3. **Raw defect counts vs defect rates (`D-020`):** Initial `q12` flagged `SKU001` (42 pump defects on `10,363` units = `0.43%`) as defective! Switching to **rate** (`>= 1.2%`) cleanly isolated `SKU006` (`1.97%`, 4–5× normal!).
4. **Right-censoring in cohorts & repeat rates:** Customers acquired in Nov 2026 haven't had 180 days to repurchase! Always filter `acquisition_date <= '2026-05-31'` (`is_mature_180d = 1`) for fair channel/cohort comparisons.
5. **SQLite integer division vs MySQL decimal division:** SQLite evaluates `3 / 10` as `0`, while MySQL evaluates `0.3000`. Always multiply numerator by `1.0` in portable SQL!

---

## 5. Performance Notes (MySQL 8.0)

- Secondary indexes in `sql/schema.sql` cover `(customer_id, order_date)`, `(order_date, sales_channel, order_status)`, `(product_id)`, `(order_id)`, and `(spend_date, channel)`.
- For BI tools hitting `v_order_profitability` repeatedly, materialise it into a scheduled nightly summary table (`CREATE TABLE mart_order_profitability AS SELECT * FROM v_order_profitability`) — views recompute window functions on every read!
- In `q06_market_basket.sql`, filtering `HAVING COUNT(*) >= 150` drops noisy rare pairs and avoids dividing by tiny denominators in Lift.
