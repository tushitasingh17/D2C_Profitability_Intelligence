# Synthetic Data Validation Report — Velora Beauty (Module 3)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Generated from `data/raw/*.csv` (`SEED = 42`, Window: `2024-12-01` to `2026-11-30`).

## 1. Headline Numbers (24 Months Combined)

| Metric | Value | Notes |
|---|---:|---|
| **Customers (Acquired)** | **40,000** | Paid: 34,018 · Organic: 5,982 |
| **Total Orders (incl. Cancelled/Failed)** | **77,846** | Placed: **76,188** · Non-placed: 1,658 |
| **Order Items (dedup)** | **145,151** | Avg 1.91 SKUs/placed order |
| **GMV (MRP, incl. GST)** | **₹11.10 Cr** (`₹110,971,949`) | Before discounts, GST, returns/RTO |
| **Discounts Given** | **₹196.1 L** (17.7% of GMV) | Incl. GST |
| **Gross Revenue (Placed, incl. GST)** | **₹9.14 Cr** | AOV (Gross): **₹1,199.22** |
| **Realised Net Revenue (ex-GST, net of Ret/RTO)** | **₹7.00 Cr** (`₹69,990,400`) | Canonical Module 1 denominator |
| **Net COGS (after RTO recovery)** | **₹2.30 Cr** | 85% RTO, 0% opened return recovery |
| **Gross Profit & Margin %** | **₹4.70 Cr (67.2%)** | On Realised Net Revenue |
| **Channel / Platform Fees** | **₹91.8 L** | Marketplace 22%, Q-Comm 28% |
| **Shipping (Fwd + Rev)** | **₹52.9 L** | Fwd: ₹47.3L · Rev: ₹5.7L |
| **Packaging + PG/COD Fees** | **₹26.8 L** | Pkg: ₹15.8L · PG/COD: ₹11.0L |
| **Pre-Marketing Contribution (CM2)** | **₹2.99 Cr (42.7%)** | Before ad spend |
| **Marketing Spend** | **₹1.62 Cr** | Blended Paid CAC: **₹477** |
| **Contribution Profit (CM3) & Margin %** | **₹1.37 Cr (19.5%)** | Headline profit metric |
| **Fixed Operating Costs** | **₹1.38 Cr** | Avg ₹5.73L/month |
| **Operating Profit (EBITDA proxy)** | **₹-1.0 L** | CM3 − Fixed Costs |
| **Avg Monthly Break-Even Net Revenue** | **₹29.4 L/mo** | Fixed/mo ÷ CM3% |
| **Repeat Rate (Completed Orders)** | **39.1%** (all) / **44.8%** (≥180d mature) | Non-RTO, non-cancelled |
| **RTO Rate / Return Rate / COD % / Late %** | **6.6% / 6.3% / 30.5% / 10.5%** | Separate denominators per D-009 |

## 2. Year 1 vs Year 2 Snapshot

| Period | Orders | Gross Rev (₹L) | Net Rev (₹L) | Avg Disc % | GM % | Mkt Spend (₹L) | CM3 (₹L) | CM3 % | Fixed (₹L) | Op Profit (₹L) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Year 1 (Dec24–Nov25) | 32,317 | 393.2 | 300.5 | 15.0% | 67.9% | 64.5 | 69.4 | 23.1% | 59.2 | 10.2 |
| Year 2 (Dec25–Nov26) | 43,871 | 520.5 | 399.4 | 19.5% | 66.7% | 97.6 | 67.1 | 16.8% | 78.3 | -11.2 |

*YoY Gross Revenue Growth: **+32.4%** · YoY Realised Net Revenue Growth: **+32.9%***

## 3. Financial Reconciliation Checks

| Check | Difference (₹) | Status | Explanation |
|---|---:|---|---|
| `orders.gross_revenue` vs `SUM(order_items.gross_line_amount)` | ₹1.00 | PASS | Small net residual from injected ±₹1 rounding drift (`dq_log`) |
| `payment_transactions` (Success net cash) vs expected billed − RTO − refunds | ₹0.00 | PASS | Exact cash-ledger reconciliation |
| `SUM(customer_acquisition.attributed_cac)` vs `SUM(marketing_spend.spend)` | ₹0.00 | PASS | Exact month-channel allocation |

## 4. Structural, FK, Date & Amount Integrity Checks (Post-Dedup In Memory)

| Check | Issues | Status | Notes |
|---|---:|---|---|
| PK unique: products.product_id | 0 | PASS | Zero duplicates required |
| PK unique: marketing_campaigns.campaign_id | 0 | PASS | Zero duplicates required |
| PK unique: customers.customer_id | 0 | PASS | Zero duplicates required |
| PK unique: customer_acquisition.customer_id | 0 | PASS | Zero duplicates required |
| PK unique: orders.order_id | 0 | PASS | Zero duplicates required |
| PK unique: order_items (dedup).order_item_id | 0 | PASS | Zero duplicates required |
| PK unique: marketing_spend (dedup).spend_id | 0 | PASS | Zero duplicates required |
| PK unique: deliveries.delivery_id | 0 | PASS | Zero duplicates required |
| PK unique: returns.return_id | 0 | PASS | Zero duplicates required |
| PK unique: payment_transactions (dedup).transaction_id | 0 | PASS | Zero duplicates required |
| PK unique: inventory.inventory_id | 0 | PASS | Zero duplicates required |
| PK unique: operating_costs.cost_id | 0 | PASS | Zero duplicates required |
| FK: orders.customer_id -> customers | 0 | PASS |  |
| FK: orders.campaign_id -> campaigns | 0 | PASS |  |
| FK: acq.customer_id -> customers | 0 | PASS |  |
| FK: acq.first_order_id -> orders | 0 | PASS |  |
| FK: acq.campaign_id -> campaigns | 0 | PASS |  |
| FK: order_items.order_id -> orders | 0 | PASS |  |
| FK: order_items.product_id -> products | 0 | PASS |  |
| FK: marketing_spend.campaign_id -> campaigns | 0 | PASS |  |
| FK: deliveries.order_id -> orders | 0 | PASS |  |
| FK: returns.order_id -> orders | 0 | PASS |  |
| FK: returns.order_item_id -> order_items (non-null) | 0 | PASS |  |
| FK: returns.product_id -> products | 0 | PASS |  |
| FK: payments.order_id -> orders | 0 | PASS |  |
| FK: inventory.product_id -> products | 0 | PASS |  |
| Date: dispatch_date >= order_date | 0 | PASS |  |
| Date: promised >= dispatch_date | 0 | PASS |  |
| Date: actual_delivery >= dispatch_date | 0 | PASS |  |
| Date: return_request >= actual_delivery | 37 | WARN (DQ) | Expected small DQ ticketing glitches |
| Date: refund_date >= return_request_date | 0 | PASS | Expected small DQ ticketing glitches |
| Amount: orders.gmv == SUM(line_gmv) [<=₹0.05] | 0 | PASS |  |
| Amount: orders.gross_rev vs SUM(oi_gross) [>₹0.05] | 389 | WARN (DQ) | Expected DQ +/-₹1 rounding drift |
| Amount: orders.gross_rev vs SUM(oi_gross) [>₹1.05] | 0 | PASS |  |
| Amount: refund_amount <= gross_line_amount | 0 | PASS |  |
| Count: marketing clicks <= impressions | 0 | PASS |  |
| Inventory: closing == opening+recv-sold+ret-dmg | 0 | PASS |  |
| Inventory: closing_stock >= 0 | 0 | PASS |  |

## 5. Controlled Data-Quality Audit (Raw CSVs — Left Dirty Intentionally)

| Anomaly Type | Observed Count | Expected Source |
|---|---:|---|
| Exact duplicate rows (`order_items` / `marketing_spend` / `payment_transactions`) | 217 / 32 / 85 | Stage G |
| Messy city spellings (`customers.city` / `orders.shipping_city`) | 1000 / 1946 | Stage G |
| Placeholder discount codes (`'n/a'`, `'-'`, `'  '`) | 415 | Stage G |
| Missing `age_group` / `gender` / `pincode` / `state` (`customers`) | 2400 / 1600 / 1200 / 200 | Stage G |
| Missing `utm_source` (`customer_acquisition`) | 2000 | Stage G |
| Missing `shipping_state` (`orders`) | 233 | Stage G |
| Missing `actual_delivery_date` on `Delivered` rows | 152 | Stage G |
| Goodwill refunds (`order_item_id IS NULL`) | 76 | Stage E realism |
| Pre-delivery return request date glitches | 37 | Stage G |

## 6. Plausibility Benchmarks (Indian D2C Skincare)

| Benchmark | Observed | Plausible Range | Status |
|---|---:|---|---|
| Blended Realised Gross Margin % | 67.2% | 60%–75% (Indian D2C skincare) | PASS |
| Contribution Margin (CM3) % | 19.5% | 8%–25% (pre-overhead) | PASS |
| Blended Paid CAC vs Gross AOV | ₹477 (0.40× AOV) | 0.35×–0.70× AOV (Indian beauty) | PASS |
| Overall Dispatched RTO Rate | 6.6% | 5%–15% blended across channels | PASS |
| Post-Delivery Return Rate | 6.3% | 3%–8% of delivered (skincare) | PASS |
| COD Share of Placed Orders | 30.5% | 30%–55% (India blended) | PASS |
| YoY Gross Revenue Growth | +32.4% | +25%–40% (per brief) | PASS |
| Mature 180d+ Repeat Rate | 44.8% | 25%–50% D2C skincare | PASS |

## 7. Distribution Snapshots

### Category Gross Margin & Discount Profile (Placed Order Lines)
| Category | Units | Placed Net Rev (₹L) | Avg Disc % | Placed GM % | Returned % of Deliv. Units |
|---|---:|---:|---:|---:|---:|
| Serums | 47,103 | 308.2 | 16.2% | 75.6% | 4.25% |
| Sunscreens | 40,372 | 172.1 | 19.6% | 61.5% | 2.63% |
| Moisturizers | 27,070 | 137.2 | 16.2% | 68.5% | 3.24% |
| Cleansers | 36,836 | 105.4 | 21.1% | 59.0% | 2.46% |
| Toners | 13,770 | 51.4 | 15.9% | 69.8% | 3.25% |

### RTO Rate by City Tier & Payment Mode
| City Tier | Payment | Dispatched | RTO | RTO % |
|---|---|---:|---:|---:|
| Tier-1 | COD | 10,411 | 930 | 8.9% |
| Tier-1 | Prepaid | 36,969 | 617 | 1.7% |
| Tier-2 | COD | 11,121 | 2,607 | 23.4% |
| Tier-2 | Prepaid | 14,056 | 352 | 2.5% |
| Tier-3 | COD | 1,720 | 443 | 25.8% |
| Tier-3 | Prepaid | 1,911 | 44 | 2.3% |

## 8. Proof-of-Realism Charts

1. `reports/figures/m3_validation_01_monthly_pnl.png` — Monthly Net Revenue, CM3, and Operating Profit
2. `reports/figures/m3_validation_02_category_seasonality.png` — Summer sunscreen & winter moisturizer cycles
3. `reports/figures/m3_validation_03_aov_distribution.png` — Right-skewed Indian D2C order-value distribution
4. `reports/figures/m3_validation_04_rto_tier_payment.png` — COD vs Prepaid RTO gap by city tier
5. `reports/figures/m3_validation_05_channel_mix_and_cac.png` — Q-Comm expansion & paid CAC drift

## 9. Assumptions & Caveats

- All SKUs use `18%` GST (HSN 3304 baseline). Marketing spend is modelled ex-GST (assuming input tax credit).
- Opened skincare returns assume `0%` resalable COGS recovery; unopened RTO parcels assume `85%` recovery.
- Platform-reported conversions/revenue (`marketing_spend`) intentionally exceed DB-attributed orders to simulate self-attribution inflation.
- No causal claims can be drawn from observational channel comparisons alone; experiments (geo holdouts) are needed in real businesses.
- Planted patterns are documented separately in `docs/_answer_key.md` (do not open until Module 9).
