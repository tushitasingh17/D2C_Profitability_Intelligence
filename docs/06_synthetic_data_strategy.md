# Synthetic Data Generation Strategy — Velora Beauty

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Blueprint for **Module 3** (`python/generate_data.py`). Uses a fixed random seed (`SEED = 42`), relative paths, and **24 complete months: `2024-12-01` to `2026-11-30`** (`D-010`).
> **Do not populate `docs/_answer_key.md` yet** — Section 6 below holds *proposed* patterns awaiting user approval.

---

## 1. Scale & Row-Count Targets

| Table | Target Rows | Notes |
|---|---:|---|
| `products` | **36 SKUs** | 8 Cleansers, 9 Serums, 7 Moisturizers, 7 Sunscreens, 5 Toners (incl. 4 mid-window launches & 2 low-performers) |
| `marketing_campaigns` | **~45** | Mix of evergreen, seasonal festive drops, creator collabs, Q-Comm visibility + `CMP_ORG` |
| `customers` | **~32,000** | Acquired steadily across 24 months with Year-2 growth (~+28–32% order/GMV growth) |
| `customer_acquisition` | **~32,000** | 1:1 with acquired customers |
| `orders` | **~105,000** | ~100k placed (`Completed`/`Returned`/`RTO`) + ~5k `Cancelled` / `Payment Failed` |
| `order_items` | **~200,000** | Avg ~1.9 lines/order (~2.2 units/order) with realistic co-purchase pairs |
| `marketing_spend` | **~14,000** | Daily active-campaign rows across 730 days |
| `deliveries` | **~100,000** | 1:1 with dispatched/placed orders |
| `returns` | **~5,000–6,000** | Post-delivery line returns + ~150 goodwill refunds |
| `payment_transactions` | **~120,000** | Charges/COD collections + failed attempts + refunds |
| `inventory` | **~2,600** | 36 SKUs × 3 warehouses × 24 months (active post-launch months) |
| `operating_costs` | **~264** | 11 subcategories × 24 months (step-changes as Velora scales) |

*(Manageable in Excel extracts, fast in MySQL 8.0, rich enough for statistical tests, cohorts, and ML!)*

---

## 2. Table-by-Table Generation Distributions & Realism Rules

### 2.1 `products` (36 SKUs)
- **MRP range (GST-inclusive):** ₹249 (minis/cleansers) to ₹1,499 (premium serums/kits).
- **COGS % of ex-GST MRP (base):**
  - Serums: `20–26%` (highest gross margin — hero category!)
  - Toners: `22–28%`
  - Moisturizers: `26–33%`
  - Cleansers: `28–36%` (heavier bottles → higher shipping weight!)
  - Sunscreens: `30–40%` (expensive UV filters + heavier promos in summer!)
- **GST rate:** `0.1800` across all skincare (HSN 3304), with clear column ready if any 12% SKU were added.
- **Recovery:** `rto_resalable_pct = 0.8500`, `return_resalable_pct = 0.0000`.
- **Weights:** `80g` (30ml serums) to `380g` (200ml cleansers / twin packs).

### 2.2 City Master & Geography Mix (28 Indian Cities)
- **Tier-1 (~54% of orders):** Mumbai, Bengaluru, Delhi NCR, Hyderabad, Chennai, Pune, Kolkata, Ahmedabad.
- **Tier-2 (~38% of orders):** Jaipur, Lucknow, Chandigarh, Indore, Surat, Kochi, Coimbatore, Bhopal, Nagpur, Vadodara, Visakhapatnam, Patna, Kanpur, Bhubaneswar, Guwahati, Ludhiana.
- **Tier-3 (~8% of orders):** Smaller regional towns (Dehradun, Mysuru, Ranchi, Raipur).
- **Shipping Zones:** Derived from Mumbai Central / Delhi Hub proximity (`Local`, `Regional`, `Metro`, `Rest of India`, `Northeast/JK`).
- **Base Freight (forward, 500g slab):** Local ₹42, Regional ₹52, Metro ₹60, Rest of India ₹78, Northeast/JK ₹98 (+ ₹20 per extra 500g; Marketplace flat ₹50–₹62; Q-Comm inward pallet ₹18–₹24/unit).

### 2.3 Seasonality & Macro Trend (Dec 2024 – Nov 2026)
- **Underlying growth:** Year 2 (Dec 2025 – Nov 2026) order volume ~**+30–35% YoY** vs Year 1, driven by aggressive Meta/Influencer spend and Quick-Commerce rollout.
- **Festive spikes:**
  - **Oct–Nov (Diwali / Navratri / Big Festive Sales):** `+55–80%` order lift (heavier discounting: 20–35% off).
  - **Aug (Independence Day / Raksha Bandhan sale):** `+20–25%` lift.
  - **Mar & Jun (End-of-Season / Pink-Sale-style events):** `+18–25%` lift.
- **Category seasonality:**
  - **Sunscreens:** Surge **`1.7×–2.0×`** in **Mar–Jun** (Indian summer); dip `0.7×` in Dec–Jan.
  - **Moisturizers:** Peak **`1.4×–1.6×`** in **Nov–Feb** (winter dry skin).
  - **Cleansers & Toners:** Slight bump **`1.2×`** during **Jul–Sep** (monsoon humidity).
  - **Serums:** Steady year-round with festive gifting spikes.
- **Day-of-week & payday effect:** `+15%` orders on **1st–5th of month** (salary/payday) and weekends (`Fri–Sun`).

### 2.4 Channel Mix Evolution (Shifting Over 24 Months)
- **Year 1:** Website `58%` | Marketplace `32%` | Quick-Commerce `10%`
- **Year 2:** Website `50%` | Marketplace `28%` | Quick-Commerce `22%` *(rapid Q-Comm expansion!)*
- **Channel fees:** Website `0%`, Marketplace `20–24%` of gross rev, Quick-Commerce `26–30%` of gross rev.
- **Packaging cost:** Website ₹25, Marketplace ₹15, Quick-Commerce ₹10 (inward case amortised).

### 2.5 Payment Mix (COD vs Prepaid)
- **Overall:** ~**62% Prepaid** (`UPI 40%`, `Card 14%`, `Wallet 5%`, `NetBanking 3%`), ~**38% COD**.
- **By City Tier:** Tier-1 `~24% COD` | Tier-2 `~50% COD` | Tier-3 `~62% COD`.
- **By Sales Channel:** Website `~42% COD` | Marketplace `~30% COD` | Quick-Commerce `~10% COD` (UPI-dominant).
- **PG / COD Fees (ex-GST):** Prepaid Website `1.9%–2.2%` of billed amount; COD Website `₹32` flat handling fee; Marketplace/Q-Comm `₹0` (bundled in platform fee).
- **Settlement lag:** Website Prepaid `T+2`, Website COD `T+7`, Marketplace `T+14`, Quick-Commerce `T+30`.

### 2.6 Discount Behaviour
- **Full-price (`0%`):** ~28% of orders
- **Light (`1–15%`):** ~34% of orders (bundles, mild first-order offer)
- **Medium (`16–25%`):** ~23% of orders (festive/creator codes)
- **Heavy (`26–40%`):** ~15% of orders (flash sales, clearance, Affiliates coupon sites, Diwali peaks — increasing in Year 2!)

### 2.7 Repeat Purchases, Acquisition Mix & CAC Drift
- **Order-level acquisition source mix:** Meta `40%`, Google `18%`, Influencers `16%`, Affiliates `10%`, Organic/Direct `16%` *(Meta share grows slightly in Y2)*.
- **CAC Drift (24 months):** Meta & Influencer CPMs/CAC inflate **`+35% to +45%`** from Dec 2024 to Nov 2026 (saturated ad auctions + broader Tier-2 targeting). Google Brand/Non-Brand drifts modestly (`+12%`).
- **Inter-order time:** Log-normal centred around **`45–65 days`** (realistic skincare bottle replenishment cycle!), shifted slightly shorter (`25–40 days`) for Quick-Commerce buyers.
- **Repeat rate differences:** Strong differentiation by channel, discount depth, and first-order product quality/return experience (see Section 3 below!).

### 2.8 Return & RTO Behaviour
- **RTO Rate (dispatched orders):**
  - Prepaid: `1.5%–3.0%` (mostly address/unreachable issues)
  - Website COD Tier-1: `10%–14%`
  - Website COD Tier-2/3: `20%–32%` (hotspot cities even higher!)
  - Quick-Commerce: `<1%`
- **Customer Return Rate (delivered orders):**
  - Baseline: `3.5%–5.5%` (higher for serums/actives due to skin reactions, lower for cleansers/sunscreens)
  - Elevated on a specific defective-pump batch SKU (see Section 3!)
- **Late deliveries:** Baseline `~6%`, rising to `18–25%` in **Monsoon (Jul–Aug)** and **Diwali peak (Oct–Nov)**.

### 2.9 `inventory` & `operating_costs`
- **`inventory`:** Tracks opening/received/sold/restocked/damaged/closing; includes realistic **summer sunscreen stockouts** (2025/2026) and slow-mover expiry write-offs.
- **`operating_costs`:** Starts ~**₹15L/mo** (Dec 2024) and steps up to ~**₹24L/mo** (Nov 2026) across Salaries, Rent & Warehousing, SaaS, Agency Retainers, Legal/Audit, and Other Overhead — realistic D2C Series-A/bootstrapped-scale overhead!

---

## 3. Proposed Planted Business Patterns (FOR APPROVAL — NOT FINAL ANSWER KEY)

> Once you approve these (or tweak them), Module 3 will embed exact effect sizes and record them strictly inside `docs/_answer_key.md` (hidden until Module 9).

| # | Business Q | Proposed Pattern | Where It Will Live |
|---:|---|---|---|
| **P1** | **Q1** (Rev +30%, Profit down) | Revenue grows **~32% YoY**, yet **CM3 Margin compresses ~6–8 pp** in Year 2 due to 4 compounding drags: rising Meta CAC (+40%), deeper avg discounts (+4–5 pp), shift toward 28%-fee Quick-Commerce, and higher COD/RTO share in Tier-2 expansion. | `orders`, `order_items`, `marketing_spend`, `deliveries` |
| **P2** | **Q2** (80/20 SKUs) | Top **7–8 SKUs (~20%)** — led by Vitamin C, Niacinamide, & Barrier Serums + Gel Sunscreen hero — generate **~65–72%** of total SKU CM3. | `products`, `order_items` |
| **P3** | **Q2 / Q12** (High-vol thin/neg SKUs) | 3–4 **high-volume SKUs** (e.g., value 200ml Cleanser, Mini Trial Pack, promo-heavy Sunscreen variant) sell lots of units but earn **<5% CM3 or negative CM3** due to heavy weight shipping, high discounts, or high COGS. | `products`, `order_items`, `deliveries` |
| **P4** | **Q3** (Best repeat channel) | **Organic/Direct** and **Google** acquire the highest-repeat customers (**~40–48%** 180-day repeat); **Influencers** sit middle (**~28–32%**); **Meta** lags (**~20–24%**); **Affiliates** are lowest (**~12–16%**, coupon hunters!). | `customer_acquisition`, `orders` |
| **P5** | **Q4** (Meta true profitability) | **Meta** looks strong on platform-reported ROAS (**~3.5–4.2×**) and decent on attributed Gross ROAS (**~2.7–3.2×**), **but** after GST, discounts, returns, RTO, fulfilment, and rising CAC, Meta **POAS falls below 1.0× (net CM3 negative on Order 1 and borderline/negative on Year-2 cohorts!)**. | `marketing_spend`, `customer_acquisition`, `orders`, `returns`, `deliveries` |
| **P6** | **Q5** (Cohort LTV) | Early non-festive **Q1/Q2 2025 Organic/Google-weighted cohorts** achieve highest 12-month Net CLV; **Oct–Nov 2025 Diwali discount-heavy & Meta-heavy cohorts** show the sharpest Month-1→Month-3 drop-off and lowest LTV:CAC. | `customer_acquisition`, `orders` |
| **P7** | **Q6** (Market basket pairs) | Realistic skincare routine bundles co-occur strongly (**lift 1.8×–3.2×**): *Gentle Cleanser + Hydrating Toner*, *Vitamin C Serum + Matte Sunscreen SPF 50*, *Niacinamide Serum + Ceramide Moisturizer*, *Salicylic Cleanser + Oil-Free Moisturizer*. | `order_items` |
| **P8** | **Q7** (High-rev low-margin cities) | **3–4 Tier-2 North/East cities** (e.g., *Lucknow, Jaipur, Patna, Kanpur/Guwahati*) generate top-12 revenue **yet yield near-zero or negative CM3 %** driven by **55–68% COD share, 24–32% RTO, and Rest-of-India/NE freight**. Contrast with **Bengaluru, Mumbai, Pune, Hyderabad** (high prepaid, strong CM3 %). | `orders`, `deliveries`, `returns` |
| **P9** | **Q8** (Discount-led vs full-price) | Customers whose first order had **≥25% discount** repeat **~40–50% less often**, return slightly more, and generate **much lower 180-day Net CLV** than full-price / ≤10% first-order buyers *(observational association — note self-selection caveat!)*. | `orders`, `order_items`, `customer_acquisition` |
| **P10** | **Q9** (Shipping +10%) | Shipping is a substantial variable line; a **+10% courier cost hike** noticeably compresses thin-margin Website & Tier-2 COD orders (pushing borderline cities/SKUs from barely positive into negative CM3!). | `deliveries` |
| **P11** | **Q10** (Spend shift) | Wide gap in **Contribution-Adjusted ROAS (POAS)** across channels (`Google` & `QComm targeted` > `Influencers` > `Meta` & `Affiliates`), making channel reallocation compelling *subject to diminishing-returns & incrementality caveats*. | `marketing_spend`, `customer_acquisition`, `orders` |
| **P12** | **Q11** (Predictable high-value customers) | Early 30-day signals predict next-180-day CM2 strongly enough for ML to beat simple baselines: **2nd order within 30 days**, **prepaid**, **low first-order discount**, **serum in Order 1**, **Tier-1**, **no return/RTO**, **Google/Organic**. | `customer_acquisition`, `orders`, `order_items`, `returns`, `deliveries` |
| **P13** | **Q12** (Product defect anomaly) | **1–2 Serums** suffer a **mid-2025 packaging/pump defect wave** (`return_reason = 'Pump / Packaging Defect'`), spiking SKU return rate from ~4% to **~14–18%** for 4 months (fixable quality issue → *"Improve"* rather than discontinue!). | `returns`, `order_items`, `products` |
| **P14** | **Q12** (Stockout & slow-mover expiry) | **Hero Gel Sunscreen** hits **stockouts (8–14 days)** during **May 2025/2026 peak summer** (lost revenue!), while **2–3 niche Toners/Moisturizers** pile up slow inventory + expiry write-offs (**candidates to discontinue**). | `inventory`, `products` |

*(Bonus subtle realism: **Platform over-attribution** — Meta's `platform_reported_revenue` exceeds DB-attributed `orders.gross_revenue` by ~25–35%, illustrating view-through/cross-channel double counting!)*

---

## 4. Controlled Data Quality Realism Plan (Stage G — Injected into `data/raw/*.csv`)

All anomalies below are injected **after** clean generation, logged with exact counts in the Module 3 validation report, and cleaned systematically in **Module 6 (`01_data_cleaning.ipynb`)**:

| # | Anomaly Type | Tables & Columns | Approx. Rate | Purpose (Learning Value) |
|---:|---|---|---:|---|
| 1 | **Missing demographic/UTM fields** | `customers.age_group` (~6%), `gender` (~4%), `pincode` (~3%), `state` (~0.5%), `customer_acquisition.utm_source` (~5%) | 0.5–6% | Realistic null profiling & imputation vs "Unknown" category |
| 2 | **Inconsistent city spellings & whitespace** | `customers.city`, `orders.shipping_city` (e.g., `'Bangalore'`, `'bengaluru '`, `'BLR'`, `'Bombay'`, `'New Delhi'`, `'Delhi NCR'`) | ~2.5% | Classic Indian geo string-standardisation exercise |
| 3 | **Exact duplicate rows** | `order_items` (~0.15%), `marketing_spend` (~0.2%), `payment_transactions` (~0.1%) | 0.1–0.2% | Deduplication before PK/UNIQUE load (prevents double counting!) |
| 4 | **Late deliveries** | `deliveries.actual_delivery_date > promised_delivery_date` | ~6% base, 20%+ peak | Real monsoon & Diwali ops SLA issue (not a data bug — kept!) |
| 5 | **Refunds without physical returns** | `returns` (`return_status = 'Goodwill Refund No Return'`, `order_item_id = NULL`) | ~150 rows | Teaches `LEFT JOIN` care and separating goodwill credits |
| 6 | **Placeholder promo strings** | `orders.discount_code` (`'n/a'`, `'-'`, `'  '`) | ~0.8% | Cleaning fake strings into proper `NULL` |
| 7 | **Minor header-vs-line rounding drift** | `orders.discount_amount` / `gross_revenue` (±₹1.00 vs `SUM(order_items)`) | ~0.5% | Real ERP coupon-proration rounding reconciliation tolerance |
| 8 | **Rare missing delivery date** | `deliveries.actual_delivery_date` on `Delivered` rows | ~0.2% | Webhook sync failure edge case |
| 9 | **Rare pre-delivery return timestamp** | `returns.return_request_date < deliveries.actual_delivery_date` (1–3 days early) | ~0.1% | Manual CS ticketing error check |
| 10 | **Payment-failed retries** | `payment_transactions` (`Failed Attempt` followed by `Success`) | ~4% of prepaid | Teaches filtering `transaction_status = 'Success'` |
| 11 | **Platform over-attribution** | `marketing_spend.platform_reported_revenue` > DB attributed rev | Meta +25–35%, Inf +15% | Real analytical trap for Question 4! |

*(Clean version note: In Module 5 MySQL loading, our loader will apply documented deduplication/sanitation staging steps so strict PK/FK/`CHECK` constraints pass with zero silent drops — keeping raw CSVs untouched as immutable evidence!)*
