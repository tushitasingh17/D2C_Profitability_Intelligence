# KPI Definitions — Single Source of Truth

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Every Excel sheet, SQL view, Python notebook, ML metric, and Power BI DAX measure in this project **must** follow these exact definitions and reconcile to them. If two tools disagree, stop and fix the discrepancy before moving forward.

---

## 1. Global Calculation Rules & Conventions

| Rule | Canonical Definition |
|---|---|
| **Currency** | INR (`₹`), rounded to 2 decimal places internally; displayed to whole `₹` (or `₹ Lakhs / Cr`) in visuals. |
| **List Price / GST** | Consumer MRP (`list_price`) is **GST-inclusive** (standard Indian B2C convention; 18% GST baseline on skincare unless specified otherwise per SKU). |
| **Included Orders** | `order_status` values considered "placed" exclude payment-failed/abandoned attempts and pre-dispatch cancellations unless explicitly noted. *(Exact status enum locked in Module 2.)* |
| **Realised vs Placed** | Headline **Net Revenue** is **ex-GST and net of returns & RTO reversals** (Credit Note accounting). Where a waterfall shows "Placed Net Revenue," it is explicitly labelled. |
| **Two Contribution Tiers** | **CM2** = Pre-Marketing Contribution Profit (after COGS, fees, fulfilment, PG, return/RTO losses). **CM3 ("Contribution Profit")** = Velora's headline metric (**CM2 − Allocated Marketing Spend**). |
| **Marketing Cost Allocation** | **P&L / Monthly / Channel level:** exact `marketing_spend` (zero allocation error). **Customer-level (CLV):** actual `customer_acquisition.attributed_cac`. **Order / SKU / City level:** `marketing_spend` allocated pro-rata by placed order's share of Gross Revenue within `(month, channel)` so totals reconcile 100% to `marketing_spend`. *(Logged in `decision_log.md` `D-006`.)* |
| **Return vs RTO Denominators** | **RTO Rate** divides by **Dispatched Orders** (happens *before* delivery). **Return Rate** divides by **Delivered Orders** (happens *after* delivery). |
| **Return/RTO Stock Recovery** | Opened customer skincare returns = **0% resalable** (full COGS retained as cost). Unopened RTO parcels = **85% resalable** (COGS credited back; 15% write-off). |
| **Churn Window (Non-Subscription)** | **90 days** without a completed (non-RTO, non-cancelled) order as of snapshot date (sensitivity checked at 60 and 120 days). |

*Note on column names:* Planned `table.column` names below align to the 12 tables we will formally design in Module 2 (`customers`, `orders`, `order_items`, `products`, `marketing_campaigns`, `marketing_spend`, `customer_acquisition`, `returns`, `deliveries`, `inventory`, `operating_costs`, `payment_transactions`). Any name adjustments in Module 2 will be reflected back here.

---

## 2. Revenue KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **GMV** (Gross Merchandise Value) | Total catalog value of placed orders at full MRP before discounts, GST, returns, or RTO. Shows raw demand/scale. | `SUM(order_items.quantity * order_items.unit_list_price)` *(placed, non-cancelled orders)* | `₹` | Order / Day / Month / SKU | Treating GMV as cash earned; including failed payments; confusing with Net Revenue. | 1 unit at ₹1,000 MRP = **₹1,000.00 GMV**. |
| **Gross Revenue** | Actual billed order value *after* discounts, *still including* GST, before returns/RTO reversals. What the customer agrees to pay. | `SUM(order_items.gross_line_amount)` *(equals `GMV − Discounts`, incl. GST)* | `₹` | Order / Day / Month / SKU | Forgetting GST is inside Gross Revenue; subtracting discounts twice. | ₹1,000 − 15% discount (₹150) = **₹850.00 Gross Revenue**. |
| **Net Revenue** *(headline realised)* | True top-line revenue Velora keeps: ex-GST, net of discounts, customer return refunds, and RTO reversals. Base denominator for margin %. | `SUM(order_items.gross_line_amount / (1 + products.gst_rate)) - SUM(returns.refund_amount / (1 + products.gst_rate)) - SUM(CASE WHEN deliveries.delivery_status = 'RTO' THEN order_items.gross_line_amount / (1 + products.gst_rate) ELSE 0 END)` | `₹` | Order / Customer / SKU / Day / Month | Leaving GST in revenue; ignoring RTO/return reversals (inflating revenue by 10–15%). | 100 placed orders × ₹720.34 ex-GST = ₹72,034; less 5 returned (−₹3,601.70) & 8 RTO (−₹5,762.72) = **₹62,669.58 Net Revenue**. |
| **AOV** (Average Order Value) | Average billed value per placed order (state explicitly if Gross vs Net basis; headline uses **Gross Revenue** per placed order so shoppers/ops can compare basket size, with Net AOV shown alongside). | `SUM(order_items.gross_line_amount) / COUNT(DISTINCT orders.order_id)` | `₹ / order` | Channel / City / Month / Customer | Dividing line-item count instead of `DISTINCT order_id` (understates AOV); mixing GMV and Net AOV without labelling. | ₹8,50,000 Gross Revenue ÷ 1,000 orders = **₹850.00 AOV**. |
| **Revenue Growth (MoM % / YoY %)** | Rate of change in **Net Revenue** versus prior month (MoM) or same month prior year (YoY). | `MoM: (NetRev_t - NetRev_{t-1}) / NULLIF(NetRev_{t-1}, 0)`<br>`YoY: (NetRev_t - NetRev_{t-12}) / NULLIF(NetRev_{t-12}, 0)` | `%` | Month / Channel / Category | Reading festive MoM spikes (Diwali) as permanent growth; comparing incomplete current month to full prior month. | Oct Net Rev ₹1.20 Cr vs Sep ₹0.96 Cr → **+25.0% MoM**. |

---

## 3. Profitability KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **COGS** *(Net of Resalable Recovery)* | Direct manufacturing & primary packaging cost of sold goods (ex-GST), minus inventory value recovered on undamaged RTO units. | `SUM(order_items.quantity * products.unit_cost) - SUM(CASE WHEN deliveries.delivery_status = 'RTO' THEN order_items.quantity * products.unit_cost * products.rto_resalable_pct ELSE 0 END)` | `₹` | Order / SKU / Month | Double-counting COGS on returned goods; assuming opened skincare returns are resalable. | 100 units × ₹210 = ₹21,000; 8 RTO units × ₹210 × 85% = ₹1,428 recovered → **₹19,572.00 Net COGS**. |
| **Gross Profit** | Net Revenue minus Net COGS — measures product economics *before* channel fees, fulfilment, returns shipping, and ads. | `Net Revenue - Net COGS` | `₹` | Order / SKU / Month | Celebrating high Gross Profit while ignoring shipping, discounts, and marketing. | ₹62,669.58 − ₹19,572.00 = **₹43,097.58 Gross Profit**. |
| **Gross Margin %** | Share of realised Net Revenue remaining after COGS. | `Gross Profit / NULLIF(Net Revenue, 0)` | `%` | Order / SKU / Category / Month | Dividing by GMV or Gross Revenue (inflates or deflates ratio inconsistently across discount levels). | ₹43,097.58 ÷ ₹62,669.58 = **68.8% Gross Margin** *(vs 70.8% on single delivered order before return/RTO mix)*. |
| **Contribution Profit** *(CM3; headline)* | Rupees left after **all** variable costs (COGS, channel commissions, outbound & reverse shipping, packaging, PG/COD fees) **and** allocated marketing spend. Funds fixed costs and profit. *(Pre-marketing subtotal = **CM2**.)* | `CM2 = Net Revenue - Net COGS - SUM(orders.channel_fee) - SUM(deliveries.shipping_cost + deliveries.reverse_shipping_cost) - SUM(orders.packaging_cost) - SUM(payment_transactions.gateway_fee)`<br>`Contribution Profit (CM3) = CM2 - Allocated Marketing Spend` | `₹` | Order / Customer / SKU / City / Month | Excluding shipping, RTO, PG fees, or marketing; using inconsistent CM2 vs CM3 labels across reports. | Single Website ₹1,000 MRP unit (15% disc): CM2 ₹316.32 − ₹220.00 ads = **₹96.32 CM3**. |
| **Contribution Margin %** | Share of realised Net Revenue remaining as CM3 to cover fixed costs and profit. | `Contribution Profit (CM3) / NULLIF(Net Revenue, 0)` | `%` | Order / Customer / SKU / City / Month | Averaging percentages across SKUs instead of summing `CM3` ÷ summing `Net Revenue` (Simpson's paradox). | ₹96.32 ÷ ₹626.70 realised net rev = **15.4%** *(or ₹96.32 ÷ ₹720.34 placed net rev = **13.4%**; always keep numerator and denominator on the same basis! — note: headline uses **Realised Net Revenue**).* |

---

## 4. Customer KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **CAC** (Customer Acquisition Cost) | Paid marketing spend required to acquire one new paying customer. | `Blended Paid CAC = SUM(marketing_spend.spend) / COUNT(DISTINCT customer_acquisition.customer_id [paid channels])`<br>`True Blended CAC (incl. organic) = SUM(marketing_spend.spend) / COUNT(DISTINCT customers.customer_id [new in period])` | `₹ / customer` | Month / Channel / Campaign | Dividing spend by *all* orders (including repeats); mixing paid-only and total-customer denominators silently. | ₹10,00,000 Meta spend ÷ 2,000 Meta-acquired customers = **₹500.00 Paid CAC**. |
| **CLV** (Customer Lifetime Value) | **Two explicit variants (always labelled):**<br>1. **Historical Realised Net CLV:** net profit earned from a customer *so far* over observed window.<br>2. **12-Month Cohort CLV:** average cumulative CM2 per acquired customer over 12 months *minus* acquisition CAC *(method: empirical cohort profit sum — no naive perpetuity division until retention stabilises)*. | `Historical Net CLV = SUM(CM2 per customer over observation window) - customer_acquisition.attributed_cac`<br>`(Gross CLV before CAC = SUM(CM2); Predictive 90/180-day contribution profit built in Module 7.)` | `₹ / customer` | Customer / Cohort / Channel | Computing CLV on **Gross Revenue** instead of **CM2 profit** (massive overstatement); subtracting CAC twice when using CM3. | Customer orders 3× yielding ₹316.32 CM2 each (= ₹948.96); acquired at ₹500 CAC → **₹448.96 Net CLV** *(LTV:CAC = 948.96 ÷ 500 = **1.90×**)*. |
| **Repeat Purchase Rate** | Share of customers (with at least 1 completed non-RTO order) who place 2 or more completed non-RTO orders within the window (e.g., all-time or 90-day cohort window). | `COUNT(DISTINCT customer_id with >= 2 completed orders) / NULLIF(COUNT(DISTINCT customer_id with >= 1 completed order), 0)` | `%` | Cohort / Channel / Period | Including very recent customers (e.g., acquired 5 days ago) in a 90-day repeat rate — right-censoring bias! | Out of 1,000 Jan-cohort buyers, 320 placed a 2nd completed order within 180 days → **32.0% Repeat Rate**. |
| **Purchase Frequency** | Average number of completed (non-RTO, non-cancelled) orders per active customer in a defined period. | `COUNT(DISTINCT orders.order_id [completed]) / NULLIF(COUNT(DISTINCT orders.customer_id [completed]), 0)` | `orders / customer` | Month / Quarter / Year / Cohort | Mixing time periods (12-month orders ÷ 1-month customers); counting RTO orders as successful purchases. | 1,650 completed orders ÷ 1,000 unique buyers over 6 months = **1.65 orders/customer**. |
| **Churn Rate** *(non-subscription)* | Share of previously active customers who have **not** placed a completed order in the last **90 days** as of snapshot date `T` (sensitivity tested at 60 & 120 days). | `COUNT(DISTINCT customer_id where last_completed_order_date < T - 90 days AND first_order_date <= T - 90 days) / NULLIF(COUNT(DISTINCT customer_id where first_order_date <= T - 90 days), 0)` | `%` | Snapshot / Cohort / Channel | Calling someone "churned" 15 days after buying a 60-day serum bottle; treating non-subscription churn like SaaS cancellation. | Of 5,000 customers acquired ≥90 days ago, 3,250 have not ordered in the last 90 days → **65.0% Churned (90d)** *(35% retained/active)*. |

---

## 5. Marketing KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **Marketing Spend** | Total paid media, creator/influencer fees, and affiliate commissions incurred in a period (ex-GST if GST input tax credit claimed; flag assumption in Module 2). | `SUM(marketing_spend.spend)` | `₹` | Day / Campaign / Channel / Month | Ignoring agency/influencer flat retainers or affiliate payouts; double-joining daily spend to multi-item orders! | Meta ₹6,00,000 + Google ₹2,50,000 + Influencers ₹1,50,000 + Affiliates ₹50,000 = **₹10,50,000**. |
| **ROAS** *(Attributed)* | Platform/last-click attributed Gross Revenue generated per ₹1 of ad spend. **Warning:** measures *correlation/attribution*, NOT incremental profit or causation! | `SUM(attributed_gross_revenue) / NULLIF(SUM(marketing_spend.spend), 0)`<br>*Companion metric:* **Contribution-Adjusted ROAS (POAS)** = `SUM(attributed_order_CM2) / NULLIF(SUM(marketing_spend.spend), 0)` | `×` (ratio) | Day / Campaign / Channel / Month | Treating 3.0× ROAS as "profitable" without checking margins/returns; ignoring self-attributed double-counting across platforms. | ₹40,00,000 attributed revenue ÷ ₹10,00,000 Meta spend = **4.00× ROAS** *(yet POAS might be **0.85×** = losing money!)*. |
| **CAC by Channel** | Paid marketing spend for channel `c` divided by new customers attributed to channel `c`. | `SUM(marketing_spend.spend WHERE channel = c) / NULLIF(COUNT(DISTINCT customer_acquisition.customer_id WHERE channel = c), 0)` | `₹ / customer` | Channel / Month / Campaign | Comparing Meta cold-prospecting CAC directly to Brand-Search Google CAC (brand search harvests existing intent!). | Google spend ₹2,50,000 ÷ 625 Google-acquired customers = **₹400.00 CAC**. |
| **Conversion Rate** | Share of clicks/sessions that convert into a placed order. *(Requires `clicks` or `sessions` stored in `marketing_spend` — planned in Module 2; otherwise reported strictly as click-to-order CVR.)* | `COUNT(DISTINCT attributed_orders) / NULLIF(SUM(marketing_spend.clicks), 0)` *(or `sessions` where available)* | `%` | Channel / Campaign / Day | Dividing *total* website orders (incl. organic/email) by *paid* ad clicks; comparing Meta view-through orders to Google clicks. | 400 orders ÷ 20,000 ad clicks = **2.0% Click-to-Order CVR**. |

---

## 6. Product KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **SKU Profitability** | Total **Contribution Profit (CM3)** generated by a specific SKU after its revenue, discounts, GST, COGS, fees, allocated shipping/packaging/PG, return/RTO losses, and allocated marketing. | `SKU Net Revenue - SKU Net COGS - SKU Allocated Fees/Fulfilment/PG - SKU Allocated Marketing` *(reconciles to total CM3)* | `₹` | SKU / Month | Ranking SKUs purely by units sold or Gross Revenue (hides high-return, heavy-discount money losers). | Vitamin C Serum: ₹18,00,000 Net Rev → **₹3,40,000 CM3** vs Hydrating Mist: ₹6,00,000 Net Rev → **−₹35,000 CM3**. |
| **Product Margin %** | Gross Margin % and CM2 Margin % of a SKU (pre-marketing product strength, useful to decide **reprice vs fix vs discontinue**). | `SKU Gross Margin % = (SKU Net Rev - SKU Net COGS) / NULLIF(SKU Net Rev, 0)`<br>`SKU CM2 % = SKU CM2 / NULLIF(SKU Net Rev, 0)` | `%` | SKU / Category | Mixing unit-price-based margin with cost-plus *markup* (`(P−C)/C` ≠ `(P−C)/P`!). | Price ex-GST ₹720.34, COGS ₹210 → **70.8% Gross Margin** *(note: markup is 243% — never confuse the two!)*. |
| **Sales Mix %** | Share of total **Net Revenue** (or Units) contributed by a SKU or category. Useful to diagnose margin drift when mix shifts toward lower-margin SKUs (e.g., sunscreen sale bundles). | `SKU_or_Category Net Revenue / NULLIF(Total Net Revenue, 0)` | `%` | SKU / Category / Month / Channel | Computing sales mix on units alone (a ₹199 cleanser looks equal to a ₹1,299 serum). | Serums ₹42L ÷ Total ₹100L Net Revenue = **42.0% Sales Mix**. |
| **SKU Return Rate** | Percentage of *delivered* units/order-lines of a SKU that customers return (spots quality, leakage, pump-defect, or skin-reaction issues). | `SUM(returns.returned_quantity) / NULLIF(SUM(delivered order_items.quantity), 0)` | `%` | SKU / Category / Reason | Including RTO parcels in SKU Return Rate (blames product quality for COD refusal!). | 45 returned units ÷ 900 delivered units of Niacinamide Serum = **5.0% SKU Return Rate**. |

---

## 7. Operations KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **RTO Rate** | Share of *dispatched* orders that fail delivery and return to origin (never accepted by buyer). Major Indian COD bleed! | `COUNT(DISTINCT orders WHERE deliveries.delivery_status = 'RTO') / NULLIF(COUNT(DISTINCT dispatched orders), 0)` | `%` | Order / City / Payment Method / Month | Reporting RTO on **all** orders instead of splitting COD vs Prepaid (blended 10% can hide **25% COD RTO**!). | 120 RTO ÷ 1,000 dispatched COD orders = **12.0% COD RTO Rate**. |
| **Return Rate** *(Order-level)* | Share of *delivered* orders where the customer requests a post-delivery return. | `COUNT(DISTINCT returns.order_id) / NULLIF(COUNT(DISTINCT orders WHERE deliveries.delivery_status = 'Delivered'), 0)` | `%` | Order / SKU / City / Channel | Using total *placed* orders in denominator (artificially lowers return rate when RTO is high). | 45 returned orders ÷ 900 delivered orders = **5.0% Return Rate**. |
| **Fulfilment Cost** *(per order)* | Total variable cost to pack, ship, deliver, and reverse-process an order (excl. product COGS & channel commission). | `(SUM(deliveries.shipping_cost + deliveries.reverse_shipping_cost) + SUM(orders.packaging_cost) + SUM(payment_transactions.gateway_fee)) / NULLIF(COUNT(DISTINCT orders.order_id), 0)` | `₹ / order` | Order / Channel / City | Counting only *outbound* shipping and forgetting reverse courier fees, packaging, and PG/COD fees. | Outbound ₹65 + Pack ₹25 + PG ₹17 + expected reverse ₹7.65 = **₹114.65 / placed order**. |
| **Shipping Cost** *(per order)* | Total 3PL courier cost (forward + reverse return + RTO freight) per dispatched order. | `SUM(deliveries.shipping_cost + deliveries.reverse_shipping_cost) / NULLIF(COUNT(DISTINCT dispatched orders), 0)` | `₹ / order` | Order / City / Tier / Courier | Reporting rate-card slab (₹55) while ignoring weight discrepancies, Zone-D surcharges, and reverse shipping! | ₹65 outbound + (₹65 × 5% return) + (₹55 × 8% RTO) = **₹72.65 / dispatched order**. |

---

## 8. Financial KPIs

| KPI Name | Business Meaning | Exact Formula (`table.column`) | Unit | Grain | Common Mistakes | Worked Example |
|---|---|---|---|---|---|---|
| **Fixed Costs** | Overheads that do not change directly with monthly order volume (salaries, rent, SaaS, retainers, admin). | `SUM(operating_costs.amount WHERE cost_type = 'Fixed')` | `₹` | Month / Category | Classifying performance marketing as fixed (it scales with orders/growth) or ignoring founder/tech salaries. | Salaries ₹12L + Rent ₹3L + SaaS ₹1.5L + Other ₹1.5L = **₹18,00,000 / month**. |
| **Variable Costs** | All costs directly driven by orders, units, and variable acquisition campaigns. | `Net COGS + Channel Fees + Shipping (fwd + rev) + Packaging + PG/COD Fees + Variable Marketing Spend` | `₹` | Order / Month | Forgetting non-refundable PG fees or damaged-inventory write-offs. | If Net Rev = ₹62.67L and CM3 = ₹9.63L → Variable Costs = **₹53.04L** (`84.6%` of Net Rev). |
| **Break-Even Point** *(Orders & Net Revenue)* | Minimum monthly volume where Contribution Profit exactly equals Fixed Costs (`Operating Profit = ₹0`). | `BEP (Orders) = Fixed Costs / NULLIF(Avg CM3 per Order, 0)`<br>`BEP (Net Revenue) = Fixed Costs / NULLIF(CM3 Margin %, 0)` | `orders` / `₹` | Month | Computing BEP using **Gross Margin %** instead of **CM3 Margin %** (massively understates sales needed!). | Fixed ₹18L ÷ ₹96.32 CM3/order = **18,688 orders** *(or ₹18L ÷ 15.4% CM3 = **₹1.17 Cr Net Revenue/mo**)*. |
| **Operating Profit** *(EBITDA proxy)* | Bottom-line profit from core operations before interest, taxes, depreciation & amortisation. | `Contribution Profit (CM3) - Fixed Operating Costs` | `₹` | Month / Quarter / Year | Confusing positive Contribution Profit with net profitability — a brand can have +₹10L CM3 and still lose ₹8L after ₹18L fixed costs! | ₹14.5L CM3 − ₹18.0L Fixed Costs = **−₹3.5L Operating Profit** (loss!). |

---

## 9. Core Analytics Concepts

| Concept | Business Meaning | Method / Metric Used at Velora | Output Grain | Common Mistakes | Example |
|---|---|---|---|---|---|
| **Cohort Analysis** | Grouping customers by shared start date (usually **acquisition month**) and tracking retention, repeat rate, or cumulative CM2 over Months `M0, M1, M2, …`. | Matrix of `active_customers(cohort, month_offset) / cohort_size` & cumulative Net CLV curve. | Cohort × Month-Offset | Comparing raw totals instead of % of cohort size; mixing right-censored cohorts (incomplete M6) with mature ones. | Did the Oct-2025 Diwali discount cohort retain worse at M3 (12%) than the Aug-2025 organic cohort (28%)? |
| **Segmentation** | Grouping customers, SKUs, or cities into actionable clusters with similar behaviour or economics. | **RFM** (Recency, Frequency, Monetary/Profit), discount-led vs full-price, City Tier-1 vs Tier-2, SKU 2×2 (Volume × CM2). | Customer / SKU / City | Over-segmenting into 20 clusters no team can act on; using revenue without profit (vip-looking loss makers!). | "High-Revenue, High-Discount, Low-CM3" buyers get loyalty perks/bundles instead of blanket coupons. |
| **Forecasting** | Estimating *aggregate* future series (e.g., next quarter orders, revenue, sunscreen stock demand) using trend & seasonality. | Moving average / seasonal naïve baseline vs time-series decomposition (built/discussed in Excel/Python). | Day / Week / Month / SKU | Forecasting revenue blindly without Diwali/summer spikes; ignoring price or stockout effects. | Projecting Q1 summer sunscreen demand using prior-year seasonal index to avoid stockouts. |
| **Predictive Modelling** | Estimating an *individual-level* future outcome (e.g., each customer's next-90/180-day contribution profit) from early features. | Leakage-safe time split; compare ML (Ridge, RF, HistGBR) vs mean / segment-avg / rule baselines via MAE, RMSE, R², decile lift (Module 7). | Customer (prediction snapshot) | **Data leakage** (using future order info in features); skipping simple baselines; deploying black-box models that don't beat rules. | Using only first-30-day signals to flag top-20% future-profit customers for retention spend. |

---

## 10. KPI Relationship Map

```mermaid
flowchart LR
    GMV["GMV (List Price x Qty)"] -->|"minus Discounts"| GrossRev["Gross Revenue (incl. GST)"]
    GrossRev -->|"minus GST (18%)"| PlacedNet["Placed Net Revenue (ex-GST)"]
    PlacedNet -->|"minus Returns & RTO Rev Reversals"| NetRev["Realised Net Revenue"]

    NetRev -->|"minus Net COGS"| GP["Gross Profit & Gross Margin %"]
    GP -->|"minus Channel Fees, Shipping, Pack, PG"| CM2["Pre-Mktg Contribution (CM2)"]

    MktSpend["Marketing Spend & CAC"] -->|"allocated pro-rata"| CM3["Contribution Profit (CM3) & CM %"]
    CM2 --> CM3

    CM3 -->|"minus Fixed Costs (Salaries, Rent, SaaS)"| OpProfit["Operating Profit & Break-Even"]

    ReturnsRTO["Return Rate & RTO Rate"] -->|"reduces rev + adds reverse ship + dmg COGS"| NetRev
    ReturnsRTO -->|"increases fulfilment cost"| CM2

    MktSpend -->|"÷ New Customers"| CAC["CAC by Channel"]
    CM2 -->|"sum per customer over window"| CLV["Customer CLV (minus CAC)"]
    CAC --> CLV
    Repeat["Repeat Rate & Purchase Frequency"] --> CLV
```

**Three causal chains to remember for interviews:**
1. **Top-Line Compression Chain:** Heavy Discounts → lower Gross Revenue → lower Net Revenue → Gross Margin stays high-ish, **but** fixed-per-order shipping + ads stay flat → **Contribution Profit collapses**.
2. **Customer Profit Chain:** Channel Quality → Repeat Rate & Purchase Frequency → cumulative **CM2**; subtract **CAC**, **Return Rate**, and **RTO Rate** → **Net Customer CLV**.
3. **Break-Even Chain:** Lower Contribution Margin % → more orders required to cover **Fixed Costs** → slower path to positive **Operating Profit**.

---

## 11. Correlation vs Attribution vs Causation — Why ROAS Can Lie

*(1-page reference note — must be echoed wherever marketing results appear in Excel, SQL, Python, and Power BI.)*

### The Three Different Claims

| Concept | What It Actually Says | Example at Velora | Strength of Evidence |
|---|---|---|---|
| **Correlation** | Two numbers move together. | *"Months with higher Meta spend had higher Net Revenue."* | **Weakest** — Diwali, new SKU launches, and payday sales raise *both* spend and revenue simultaneously! |
| **Attribution** | A platform's tracking rules assign credit for an order to a touchpoint (e.g., 7-day click / 1-day view on Meta, last-click on Google). | *"Meta Ads Manager reports ₹40L attributed revenue on ₹10L spend = **4.0× ROAS**."* | **Directional, biased** — platforms grade their own homework and claim credit for orders that might have happened anyway (especially retargeting & brand search). |
| **Causation (Incrementality)** | The *extra* revenue/profit that **would NOT have happened** without that ₹1 of ad spend. | *"Turning off Meta in Pune for 4 weeks lowered Pune revenue by ₹14L on ₹10L spend → **1.4× incremental ROAS**."* | **Strongest** — requires controlled experiments (or careful quasi-experiments). |

### Why Attributed ROAS Overstates Impact — A ₹10 Lakh Meta Example

Imagine Meta Ads Manager celebrates **4.0× ROAS** (`₹10L spend → ₹40L attributed Gross Revenue`):

1. **Discount & GST haircut:** ₹40L Gross Revenue ÷ 1.18 = **₹33.9L Net Revenue** (before returns/RTO).
2. **Returns, RTO, COGS & fulfilment (~56% of placed Net Rev in our Website example):** CM2 ≈ **43.9%** of ₹33.9L = **₹14.9L pre-marketing contribution** (already down to **1.49× POAS**!).
3. **Non-incremental buyers (baseline cannibalisation):** Suppose **40%** of those "Meta-attributed" orders were existing fans or Diwali bargain hunters who would have typed Velora's name into Google anyway (just exposed to an Instagram retargeting ad).
   - **True incremental CM2** = `60% × ₹14.9L` = **₹8.94L**
   - Less **₹10.0L Meta Spend** = **`−₹1.06L` incremental profit loss!**
   - *(Meta still reports 4.0× ROAS on the dashboard!)*

### Three Rules We Will Follow Throughout This Project
1. **Never** call attributed ROAS "return" or "profit" — always show **Contribution-Adjusted ROAS (POAS)** alongside it.
2. **Never** claim cutting Meta or shifting spend to Google "causes +₹X profit" from observational data alone — frame Module 4–9 scenarios as **illustrative model estimates assuming current average unit economics**, explicitly stating the **incrementality caveat**.
3. **State how a real brand would verify:** Geo-holdout experiments (test vs matched control cities), platform Conversion Lift / ghost-ad tests, post-purchase *"how did you hear about us?"* surveys, and Marketing Mix Modelling (MMM) for top-of-funnel channels like Influencers.
