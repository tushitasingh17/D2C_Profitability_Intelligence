# Decision Log — Velora Beauty D2C BI & Profitability Engine

> **SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Every schema, metric, modelling, and tooling decision is recorded here with alternatives considered and rationale. Used later for traceability and interview prep (Module 10).

## Entry Format

| Field | Description |
|-------|-------------|
| **ID** | Sequential identifier (`D-001`, `D-002`, ...) |
| **Module** | Stage where the decision was made |
| **Decision** | What was chosen |
| **Alternatives** | Reasonable options not chosen |
| **Rationale** | Why this option fits Velora's goals, realism, or constraints |
| **Assumptions / Revisit Trigger** | What would make us revisit this choice |

---

## Decisions

### D-001 — Repository Root Layout
- **Module:** Module 0 (Kick-off)
- **Decision:** Place the repository skeleton directly at the workspace root (`c:\DA_PROJECTS\D2C_Profitability_Intelligence\`) instead of creating an extra nested `velora-beauty-bi/` folder.
- **Alternatives:** Nesting everything under `c:\DA_PROJECTS\D2C_Profitability_Intelligence\velora-beauty-bi\`.
- **Rationale:** Avoids redundant nesting, keeps relative paths shorter across scripts/notebooks/Power BI, and matches standard single-project Git repo layout.
- **Assumptions / Revisit Trigger:** Revisit only if the user prefers multiple projects inside the workspace folder.

### D-002 — Primary SQL Engine (MySQL 8.0)
- **Module:** Module 1 (following user confirmation of Kick-off Q2)
- **Decision:** Use **MySQL 8.0** as the primary SQL database engine (`MySQL Server 8.0`, `Shell 8.0`, and `Workbench 8.0` are installed locally).
- **Alternatives:** SQLite (zero server setup, ships with Python), PostgreSQL (not installed).
- **Rationale:** Matches the user's explicit preference and is widely used in consumer analytics interviews (supports CTEs, window functions, foreign keys, views, strict typing).
- **Assumptions / Revisit Trigger:** Needs MySQL service running and a connection method (`mysql-connector-python` / `pymysql` / `sqlalchemy` or `mysql` CLI) verified before Module 5. Consider adding an optional lightweight SQLite export only if needed for zero-setup GitHub cloning in Module 10.

### D-003 — GST Treatment (GST-Inclusive MRP)
- **Module:** Module 1
- **Decision:** Treat consumer-facing `list_price` (MRP) as **GST-inclusive** (18% baseline GST for skincare/cosmetics, HSN 3304). Back out GST (`gross_amount / (1 + gst_rate)`) to derive ex-GST Net Revenue, and reverse GST via Credit Note logic on returned/RTO orders.
- **Alternatives:** GST-exclusive list prices (US/SaaS style); ignoring GST and calling billed value "Net Revenue."
- **Rationale:** Indian B2C retail prices (MRP) legally include GST; excluding GST from Net Revenue prevents overstating both revenue and margins by ~15.3%.
- **Assumptions / Revisit Trigger:** SKU-level `gst_rate` column retained in Module 2 in case any SKU sits in a different slab (e.g., 12% vs 18%).

### D-004 — Realised Net Revenue & Return/RTO Inventory Recovery
- **Module:** Module 1
- **Decision:** Compute headline **Net Revenue** net of customer return refunds and RTO reversals (ex-GST). Model **0% resalable COGS recovery** for opened customer skincare returns and **85% resalable COGS recovery** (15% damaged/lost write-off) for unopened RTO parcels.
- **Alternatives:** Keeping returned/RTO value in revenue and treating the full refund as an expense; assuming 100% restocking on all returns.
- **Rationale:** Follows accrual/Credit Note accounting and hygiene reality of skincare (opened serums/creams cannot be resold), while preventing double-counting of COGS on returned units.
- **Assumptions / Revisit Trigger:** Exact SKU damage/recovery % parameters to be finalised in Module 2–3.

### D-005 — Contribution Profit Definition (CM2 vs CM3)
- **Module:** Module 1
- **Decision:** Define headline **Contribution Profit** as **CM3** = `Net Revenue − Net COGS − Channel Fees − Shipping (fwd + rev) − Packaging − Payment Gateway/COD Fees − Allocated Variable Marketing Spend`. Expose **CM2** (pre-marketing contribution) as an explicit intermediate bridge metric.
- **Alternatives:** Calling pre-marketing CM2 "Contribution Profit" and keeping marketing below the line.
- **Rationale:** Velora's core problem is rising CAC + heavy discounts; folding variable marketing into headline CM3 directly answers "does an order pay for itself?" while CM2 keeps unit product economics visible.
- **Assumptions / Revisit Trigger:** None expected; both CM2 and CM3 will appear in every P&L bridge and tool.

### D-006 — Marketing Cost Allocation Rule
- **Module:** Module 1
- **Decision:** Use exact `marketing_spend` at P&L/monthly/channel grain. At **customer level (CLV)**, assign `customer_acquisition.attributed_cac`. At **order / SKU / city grain**, allocate `(month, channel)` `marketing_spend` pro-rata by each placed order's share of Gross Revenue within that `(month, channel)` so totals reconcile 100% to `marketing_spend`.
- **Alternatives:** Equal per-order split (penalises low-MRP add-on cleansers unfairly); allocating 100% of monthly spend to first orders only (distorts repeat-heavy SKU/city views).
- **Rationale:** Guarantees exact reconciliation across Excel, SQL, Python, and Power BI while avoiding distortion of low-ticket SKUs.
- **Assumptions / Revisit Trigger:** Check in Module 5 whether every `(month, channel)` with spend also has placed orders (handle zero-order edge case explicitly in Module 2/3).

### D-007 — CLV Methodology (Non-Subscription D2C)
- **Module:** Module 1
- **Decision:** Track **Historical Realised Net CLV** = `SUM(CM2 over observation window) − attributed_cac`, and **12-Month Cohort CLV** at fixed cohort maturity. Avoid naive perpetuity formula (`margin × retention / (1 - retention)`) as headline. Reserve **predicted 90/180-day contribution profit** for Module 7 ML.
- **Alternatives:** Revenue-based LTV (inflates LTV 2–3×); textbook BG/NBD or perpetuity formulas before verifying stationary retention.
- **Rationale:** Empirical CM2-based cohort sums are transparent, auditable, conservative, and directly comparable to CAC in rupees.
- **Assumptions / Revisit Trigger:** Revisit prediction horizon (90 vs 180 days) in Module 7 based on cohort maturity.

### D-008 — Non-Subscription Churn Threshold
- **Module:** Module 1
- **Decision:** Define a customer as **churned** as of snapshot date `T` if `first_order_date <= T - 90 days` and they have **no completed (non-RTO, non-cancelled) order in the last 90 days**. Run sensitivity checks at 60 and 120 days in Module 6.
- **Alternatives:** Fixed 30-day inactivity (wrong for skincare bottles lasting 45–60 days); probabilistic P(Alive) only (harder for business stakeholders to interpret).
- **Rationale:** Matches typical skincare replenishment cycle (45–60 days + buffer) and excludes newly acquired customers to prevent right-censoring bias.
- **Assumptions / Revisit Trigger:** Validate against empirical inter-order time distribution once synthetic data is generated in Module 3.

### D-009 — Separate Denominators for RTO Rate vs Return Rate
- **Module:** Module 1
- **Decision:** Define **RTO Rate** = `RTO Orders ÷ Dispatched Orders`, and **Return Rate** = `Returned Orders ÷ Delivered Orders`.
- **Alternatives:** Dividing both by total placed orders.
- **Rationale:** RTO occurs *before* delivery (usually COD refusal/fake address — an ops/payment problem), whereas returns occur *after* delivery (product quality/leakage/reaction). Separate denominators isolate the real root cause.
- **Assumptions / Revisit Trigger:** SKU-level return rate uses *returned units ÷ delivered units* for basket accuracy.

### D-010 — 24-Month Analytical Window (Dec 2024 – Nov 2026)
- **Module:** Module 1 (confirmed before Module 2)
- **Decision:** Set the synthetic dataset window to **24 complete calendar months: 2024-12-01 to 2026-11-30** (`Dec 2024 – Nov 2026`), avoiding a partial December 2026 while staying current to the build date (`Dec 2026`).
- **Alternatives:** `Apr 2024 – Mar 2026` (two completed Indian FYs, ending 8 months earlier); `Jan 2024 – Dec 2025` (older relative to Dec 2026).
- **Rationale:** Supports exact YoY comparisons (Year 2 = Dec 2025–Nov 2026 vs Year 1 = Dec 2024–Nov 2025), two full festive/Diwali & summer sunscreen cycles, mature 12-month cohorts, and leakage-free 90–180 day future ML windows.
- **Assumptions / Revisit Trigger:** Fiscal-year views (FY25/FY26/FY27 YTD) can still be tagged via the Date dimension in Modules 2 & 8.

### D-011 — MySQL 8.0 DDL & Exact `DECIMAL` Currency Types
- **Module:** Module 2
- **Decision:** Write `sql/schema.sql` using **MySQL 8.0+ InnoDB (`utf8mb4_0900_ai_ci`)** with explicit `PRIMARY KEY`, `UNIQUE`, `FOREIGN KEY`, `CHECK`, and secondary indexes. Store all money as `DECIMAL(10/12/14, 2)` and rates as `DECIMAL(5/6, 4)`.
- **Alternatives:** SQLite DDL (originally suggested in prompt); `FLOAT`/`DOUBLE` for currency.
- **Rationale:** Matches user preference (`D-002`, MySQL Workbench installed). `DECIMAL` eliminates IEEE-754 binary floating-point rounding drift across Excel, SQL, and Python reconciliation.
- **Assumptions / Revisit Trigger:** Requires MySQL 8.0.16+ for enforced `CHECK` constraints (verified installed version is MySQL 8.0).

### D-012 — Readable String Primary Keys
- **Module:** Module 2
- **Decision:** Use zero-padded readable `VARCHAR` surrogate PKs (`CUST000001`, `ORD0000001`, `SKU001`, `CMP001`, `CMP_ORG`).
- **Alternatives:** Auto-increment integer IDs (`BIGINT`).
- **Rationale:** At ~32k customers / ~105k orders (~200k lines), InnoDB join performance is effortless, while human-readable prefixes prevent accidentally joining `customer_id` to `order_id` and make Excel/SQL/Power BI inspection intuitive.
- **Assumptions / Revisit Trigger:** For >50M-row production warehouses, switch to integer/BIGINT surrogate keys.

### D-013 — Strict 3NF Separation of `customer_acquisition` + `CMP_ORG` Sentinel
- **Module:** Module 2
- **Decision:** Store acquisition channel, campaign, `first_order_id`, and `attributed_cac` exclusively in `customer_acquisition` (not duplicated on `customers`), and include a `CMP_ORG` organic row in `marketing_campaigns`.
- **Alternatives:** Putting `acquisition_channel` on `customers` as well; leaving organic `campaign_id` as `NULL`.
- **Rationale:** Prevents 3NF update anomalies between `customers` and `customer_acquisition`. Using `CMP_ORG` guarantees `INNER JOIN`s on `customer_acquisition` never silently drop organic buyers.
- **Assumptions / Revisit Trigger:** Keep `orders.campaign_id` nullable for direct repeat orders with no attributed campaign.

### D-014 — Order-Item Snapshots & Order-Header Reconciliation Totals
- **Module:** Module 2
- **Decision:** Snapshot `unit_list_price`, `unit_cost`, and `gst_rate` on `order_items`, and retain header totals (`gmv`, `discount_amount`, `gross_revenue`, `gst_amount`) on `orders`.
- **Alternatives:** Looking up `products.list_price`/`unit_cost` dynamically on join; computing `orders` totals purely via `SUM(order_items)`.
- **Rationale:** Snapshots ensure future MRP/COGS/GST changes never corrupt historical profitability. Header totals mimic real ERP/Shopify schemas and enable explicit header-vs-line reconciliation (including realistic ±₹1 rounding drift).
- **Assumptions / Revisit Trigger:** Always document reconciliation tolerances explicitly in Module 3 and Module 6.

### D-015 — Single Location for Courier Freight (`deliveries`)
- **Module:** Module 2
- **Decision:** Store **both** forward freight (`shipping_cost`) and reverse courier freight (`reverse_shipping_cost`, covering RTO and customer returns) on `deliveries` (1:0..1 with `orders`).
- **Alternatives:** Splitting return pickup freight into `returns` and RTO freight into `deliveries`.
- **Rationale:** Matches `docs/02_kpi_definitions.md` verbatim, keeps courier freight in one auditable carrier table, and prevents accidental double-counting when joining `deliveries` and `returns`.
- **Assumptions / Revisit Trigger:** If an order ever had multiple partial return pickups, split by `return_id` in a future v2 schema.

### D-016 — Platform-Reported Attribution Columns & Raw-vs-Clean Staging
- **Module:** Module 2
- **Decision:** Add `platform_reported_conversions` and `platform_reported_revenue` to `marketing_spend` (reflecting self-attribution inflation vs DB orders). Keep controlled DQ anomalies inside immutable `data/raw/*.csv`, and apply documented cleaning/deduplication before enforcing strict PK/FK/`CHECK` loads into MySQL (Module 5) and `data/processed/` (Module 6).
- **Alternatives:** Storing only real DB orders (missing the chance to demonstrate ad-platform over-attribution); keeping raw CSVs artificially spotless.
- **Rationale:** Directly teaches both analytical scepticism (platform ROAS ≠ DB truth ≠ causal incrementality) and real ETL staging hygiene (never load dirty duplicates directly into constrained production tables).
- **Assumptions / Revisit Trigger:** Confirm exact DQ rates in Module 3 Stage G validation report.

### D-017 — Generator Calibration, 40k Customers & Jan 2026 Price Hike
- **Module:** Module 3
- **Decision:** Set `SEED = 42`, `N_CUSTOMERS = 40,000` (yielding `76,188` placed / `77,846` total orders and `145,151` unique line items), calibrate monthly fixed overheads to `₹4.3L → ₹7.0L/mo` (proportional to ~₹30L–₹36L/mo Net Revenue scale), add 3 Marketplace campaigns (`CMP045`–`CMP047`, total 48 incl. `CMP_ORG`), and apply a `2026-01-01` MRP price hike on 3 hero SKUs (`SKU001` ₹899→₹949, `SKU010` ₹699→₹749, `SKU017` ₹699→₹749).
- **Alternatives:** `32k customers` with fixed ₹15L/mo overhead (unrealistic constant heavy loss); constant MRP across 24 months (leaves `order_items` price-snapshot columns untested).
- **Rationale:** Keeps Velora near Operating Profit break-even across Year 1 (`+₹10.2L`) vs Year 2 (`−₹11.2L`) while exercising historical `order_items.unit_list_price` snapshots and matching every Indian D2C plausibility benchmark (0 flags, 0 integrity failures).
- **Assumptions / Revisit Trigger:** Freeze `data/raw/` CSVs now so Modules 4–9 all reconcile to the exact same immutable snapshot (`SEED = 42`).

### D-018 — Excel Aggregated Extracts & Classic Formula Compatibility
- **Module:** Module 4
- **Decision:** Build `excel/Velora_Excel_Analysis.xlsx` (15 tabs, **3,841 live formulas**, 103.8 KB) from **100%-coverage aggregated Excel Tables** (`tbl_monthly_ch`, `tbl_sku`, `tbl_city`, `tbl_acq_ch`, `tbl_disc`, `tbl_rfm`, `tbl_opex`, `tbl_controls`) rather than dumping 145k raw lines. Use classic Excel formulas (`INDEX/MATCH`, `SUMIF`, `SUMPRODUCT`, `RANK`, `IFERROR`) instead of `XLOOKUP`, and include manual PivotTable instructions on `Checks`.
- **Alternatives:** Raw 145k-row `order_items` sheet (slow 40+ MB workbook, sluggish recalc); `_xlfn.XLOOKUP` (risks `#NAME?` in older Excel/viewers).
- **Rationale:** Covers 100% of all 76,188 placed orders with `₹0.00` reconciliation difference across `KPI_Calc`, `Product_Profitability`, `Geography_Analysis`, `Marketing_Analysis`, and `data/raw` while remaining fast and universally compatible.
- **Assumptions / Revisit Trigger:** Open once in Microsoft Excel (`Ctrl+Alt+F9` + Save) to populate cached formula display values (openpyxl does not run Excel's calc engine). Also note `Scenario_Model` spend-shift uses a conservative `70%` diminishing-returns haircut input (`B12`).

### D-019 — Portable SQLite Verification Mirror Alongside Primary MySQL 8.0 SQL
- **Module:** Module 5
- **Decision:** Keep **MySQL 8.0** as the primary dialect for all SQL scripts (`sql/schema.sql`, `00_create_and_load.sql`, `views/`, `queries/`, `99_reconciliation.sql`). Also generate a clean SQLite 3.53 mirror (`data/velora_bi.db`) via `python/load_mysql.py --verify-sqlite` to execute and reconcile every view and query automatically.
- **Alternatives:** Shipping unexecuted SQL scripts blindly; abandoning MySQL 8.0 entirely.
- **Rationale:** Python MySQL drivers (`pymysql`/`mysql-connector-python`) and server credentials were not configured in this session. Executing every view & `q01`–`q12` against `velora_bi.db` caught two real bugs (`v_monthly_pnl` missing `discount_amount`, and `q12` raw-count defect false positives) and verified `11/11` `₹0.00` reconciliations.
- **Assumptions / Revisit Trigger:** User can run `sql/00_create_and_load.sql` in MySQL Workbench anytime using the exported CSVs in `data/processed/clean_for_mysql/`.

### D-020 — Rate-Based SKU Defect Flag (`>= 1.2%` vs Raw Count)
- **Module:** Module 5
- **Decision:** Switch both `q12_sku_action_matrix.sql` and `python/build_excel.py` (`Product_Profitability!T5`) from `pump_defect_units >= 20` to `pump_defect_units / delivered_units >= 0.012` (`1.2%`).
- **Alternatives:** Raw count threshold (`>= 20` units).
- **Rationale:** High-volume bestsellers (`SKU001` with 10,363 units, `0.43%` defect rate) accumulate >20 normal background defects, causing false positives; the rate threshold cleanly isolates `SKU006` (`1.97%` defect rate, ~4–5× background).
- **Assumptions / Revisit Trigger:** Re-run `python python/build_excel.py` once `Velora_Excel_Analysis.xlsx` is closed in Microsoft Excel so the workbook reflects this update.

### D-021 — Python Cleaning Pipeline (`data/processed/`), Shared `utils.py` & `pytest` Reconciliation
- **Module:** Module 6
- **Decision:** Keep `data/raw/` immutable; run `01_data_cleaning.ipynb` to deduplicate 334 exact duplicates, standardise Indian city aliases, fill missing demographics with `'Unknown'` (no fake imputation), convert placeholder promo strings to `NaN`, flag `is_missing_delivery_date` & `is_goodwill_no_return`, clamp rare pre-delivery ticket glitches, and save clean CSVs to `data/processed/`. Mirror Module 1 KPIs inside `python/utils.py` guarded by `python/tests/test_utils.py`.
- **Alternatives:** Cleaning ad hoc inside every notebook; imputing fake ages/genders/cities.
- **Rationale:** Guarantees a single reusable calculation engine verified automatically by `pytest` (`4/4 passed`, `₹0.00` diff vs Excel and SQL!). Using `'Unknown'` avoids biasing demographic shares artificially.
- **Assumptions / Revisit Trigger:** Note denominator nuance in `nb06` Test 1 (`all acquired <= May 2026` → `53.6%` vs `22.6%`) vs SQL `q08` (`>= 1 completed order` → `59.5%` vs `26.0%`) — document clearly wherever cited.

### D-022 — Time-Based ML Split, Day-30 → D31–210 CM2 Target & Baseline Bar
- **Module:** Module 7
- **Decision:** Predict `future_cm2_d31_210` (next 180d pre-marketing CM2) at `t_pred = acq_date + 30d` across `26,658` uncensored customers (`<= 2026-05-04`) using a strict chronological split (`Train 2024-12–2025-11`, `Val 2025-12–2026-02-15`, `Test 2026-02-16–2026-05-04`). Fit `P80_train = ₹771.06`, encoders, and scalers strictly on Train. Benchmark 4 ML models against 4 simple baselines.
- **Alternatives:** Random 80/20 split (leaks Year-2 promo/CAC drift!); predicting `future_gross_revenue` (rewards heavy discounters); predicting `CM3` (circular ad allocation).
- **Rationale:** Zero right-censoring, zero feature/target overlap (`<=30d` vs `31–210d`), and realistic exposure of Year-2 calibration drift (`+₹43–73` over-prediction bias). Val-selected champion `HistGradientBoosting` beat Segment Avg on Test RMSE (`₹588` vs `₹599`) and Top-20% capture (`41.9%` vs `38.8%`), while `Ridge` stayed nearly tied (`42.1%`, AUC `0.725`).
- **Assumptions / Revisit Trigger:** In production, address 180-day label latency via 90-day proxy targets and quarterly intercept recalibration.
