# Database Schema Specification — Velora Beauty (`velora_bi`)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Logical and physical schema specification for **MySQL 8.0** (InnoDB, `utf8mb4`). Every column aligns to the KPI definitions in [02_kpi_definitions.md](02_kpi_definitions.md) and covers the 24-month window **2024-12-01 to 2026-11-30** (`D-010`).

---

## 1. Architecture Overview

- **Engine:** MySQL 8.0 (`ENGINE=InnoDB`, `utf8mb4_0900_ai_ci`) — see `decision_log.md` `D-002` & `D-011`.
- **Table count:** **12 tables** (3 Dimensions, 1 Attribution Bridge, 8 Fact Tables).
- **Normalisation:** 3NF core with two deliberate analytical safeguards:
  1. **Historical price/cost/GST snapshots** on `order_items` (`unit_list_price`, `unit_cost`, `gst_rate`) so future catalog changes never rewrite past profit.
  2. **Header audit totals** on `orders` (`gmv`, `discount_amount`, `gross_revenue`, `gst_amount`) so Module 3 reconciliation detects line-item vs header mismatches.
- **Currency & precision:** `DECIMAL(10,2)` / `DECIMAL(12,2)` / `DECIMAL(14,2)` — **never `FLOAT`/`DOUBLE`** for money. Rates stored as `DECIMAL(5,4)` or `DECIMAL(6,4)` (e.g., `0.1800` = 18%).
- **Raw vs Clean Staging Note:** Controlled data-quality issues (duplicates, messy city spellings, rare orphan/date glitches) are injected into `data/raw/*.csv` in Module 3. In Module 5, **clean** data (or a staging-to-core load) satisfies the strict `PRIMARY KEY`, `UNIQUE`, `FOREIGN KEY`, and `CHECK` constraints in `sql/schema.sql`.

### Table Creation & Load Order (Avoids Circular FKs)

1. `products` *(Dim)*
2. `marketing_campaigns` *(Dim)*
3. `customers` *(Dim)*
4. `orders` *(Fact)*
5. `customer_acquisition` *(Bridge / Fact — references `customers`, `orders`, `marketing_campaigns`)*
6. `order_items` *(Fact)*
7. `marketing_spend` *(Fact)*
8. `deliveries` *(Fact)*
9. `returns` *(Fact)*
10. `payment_transactions` *(Fact)*
11. `inventory` *(Fact)*
12. `operating_costs` *(Fact)*

### Canonical `orders.order_status` Filter Rule
- **Placed orders** (GMV, Gross Revenue, AOV, placed-order denominator): `order_status IN ('Completed', 'Returned', 'RTO')`
- **Dispatched orders** (RTO Rate denominator): orders with a row in `deliveries` (`IN ('Delivered', 'RTO', 'Lost in Transit', 'In Transit')`)
- **Delivered orders** (Return Rate denominator): `deliveries.delivery_status = 'Delivered'`
- **Completed orders** (Repeat Purchase Rate, Frequency, Churn): `orders.order_status = 'Completed'` (excludes RTO, Cancelled, Payment Failed, and fully-returned orders)

---

## 2. Dimension Tables

### 2.1 `products`
- **Purpose:** Master SKU catalogue with pricing, COGS, GST slab, recovery rules, and weight.
- **Grain:** 1 row per SKU (`product_id`).
- **PK:** `product_id` | **FKs:** None.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `product_id` | `VARCHAR(12)` | NO | PK (e.g., `SKU001`) | Unique SKU surrogate key |
| `sku_code` | `VARCHAR(32)` | NO | UNIQUE (e.g., `VLR-SER-VITC-30`) | Human-readable warehouse/ERP SKU code |
| `product_name` | `VARCHAR(120)` | NO | Non-empty | Consumer product name incl. pack size |
| `category` | `VARCHAR(30)` | NO | `Cleansers`, `Serums`, `Moisturizers`, `Sunscreens`, `Toners` | Top-level skincare category |
| `sub_category` | `VARCHAR(40)` | NO | Free enum per category | Functional sub-type (e.g., Gel Sunscreen, Brightening Serum) |
| `pack_size_ml_g` | `INT` | NO | `> 0` | Net content in ml or grams |
| `list_price` | `DECIMAL(10,2)` | NO | `> 0` | Current MRP (INR, **GST-inclusive**) |
| `unit_cost` | `DECIMAL(10,2)` | NO | `> 0` and `< list_price` | Current manufacturing + primary pack COGS (INR, ex-GST) |
| `gst_rate` | `DECIMAL(5,4)` | NO | `0.0000`–`0.2800` (default `0.1800`) | Applicable Indian GST slab (HSN 3304 baseline = 18%) |
| `rto_resalable_pct` | `DECIMAL(5,4)` | NO | `0.0000`–`1.0000` (default `0.8500`) | % of unopened RTO COGS recovered to inventory |
| `return_resalable_pct` | `DECIMAL(5,4)` | NO | `0.0000`–`1.0000` (default `0.0000`) | % of opened customer return COGS recovered (0% hygiene rule) |
| `weight_grams` | `INT` | NO | `> 0` | Gross unit weight incl. bottle/carton (drives courier slab) |
| `launch_date` | `DATE` | NO | `<= 2026-11-30` | Date SKU first went live (pre-2024-12 or mid-window) |
| `is_active` | `TINYINT(1)` | NO | `0`, `1` | `1` = currently sold, `0` = discontinued |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Mandatory synthetic-data metadata flag |

### 2.2 `marketing_campaigns`
- **Purpose:** Master table of marketing campaigns across paid channels, Q-Comm visibility, and organic sentinel.
- **Grain:** 1 row per campaign (`campaign_id`).
- **PK:** `campaign_id` | **FKs:** None.
- *Note:* Includes one sentinel row (`CMP_ORG`, channel `'Organic/Direct'`, target `'All'`, objective `'Organic'`) so unattributed/organic acquisitions join cleanly without NULL FK dropouts.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `campaign_id` | `VARCHAR(16)` | NO | PK (e.g., `CMP001`, `CMP_ORG`) | Unique campaign identifier |
| `campaign_name` | `VARCHAR(120)` | NO | Non-empty | Descriptive campaign name |
| `channel` | `VARCHAR(30)` | NO | `Meta`, `Google`, `Influencers`, `Affiliates`, `Organic/Direct` | Marketing acquisition/spend channel |
| `sales_channel_target` | `VARCHAR(30)` | NO | `Website`, `Marketplace`, `Quick-Commerce`, `All` | Sales channel targeted (guides `D-006` spend allocation) |
| `objective` | `VARCHAR(30)` | NO | `Prospecting`, `Retargeting`, `Brand Search`, `Non-Brand Search`, `Festive Promo`, `Creator Drop`, `Affiliate`, `QComm Visibility`, `Organic` | Funnel role (critical for attribution critique) |
| `target_segment` | `VARCHAR(40)` | NO | e.g., `Gen Z Tier-1`, `Broad India`, `Existing Buyers` | Intended audience |
| `start_date` | `DATE` | NO | Valid date | Campaign launch date |
| `end_date` | `DATE` | YES | `NULL` or `>= start_date` | End date (`NULL` if evergreen) |
| `is_discount_led` | `TINYINT(1)` | NO | `0`, `1` | `1` if campaign pushes a coupon/discount offer |
| `promo_code` | `VARCHAR(30)` | YES | Coupon code or `NULL` | Associated promo code if any |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 2.3 `customers`
- **Purpose:** Customer demographic & geographic master profile (strictly 3NF — acquisition attributes live in `customer_acquisition`).
- **Grain:** 1 row per customer (`customer_id`).
- **PK:** `customer_id` | **FKs:** None.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `customer_id` | `VARCHAR(16)` | NO | PK (e.g., `CUST000001`) | Unique customer identifier |
| `signup_date` | `DATE` | NO | `2024-12-01`–`2026-11-30` (or slightly earlier) | Account creation / first-seen date |
| `age_group` | `VARCHAR(16)` | YES | `18-24`, `25-30`, `31-35`, `36+` | Age bracket (nullable for DQ realism) |
| `gender` | `VARCHAR(20)` | YES | `Female`, `Male`, `Non-Binary`, `Prefer not to say` | Self-reported gender |
| `city` | `VARCHAR(60)` | YES | Indian cities (raw CSV has spelling variants) | Customer home city |
| `state` | `VARCHAR(60)` | YES | Indian states/UTs | Customer state |
| `city_tier` | `VARCHAR(10)` | NO | `Tier-1`, `Tier-2`, `Tier-3` | City tier classification |
| `pincode` | `VARCHAR(10)` | YES | 6-digit Indian PIN | Delivery/billing postal code |
| `is_email_opted_in` | `TINYINT(1)` | NO | `0`, `1` | CRM retention opt-in (mostly `1` for Website, `0` for Marketplace/Q-Comm!) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

---

## 3. Bridge / Attribution Table

### 3.1 `customer_acquisition`
- **Purpose:** Links every acquired customer to their first order, acquisition channel, campaign, and attributed CAC (supports cohort LTV:CAC without mutating `customers`).
- **Grain:** 1 row per acquired customer (`customer_id`).
- **PK:** `customer_id` | **FKs:** `customer_id → customers`, `first_order_id → orders`, `campaign_id → marketing_campaigns`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `customer_id` | `VARCHAR(16)` | NO | PK, FK → `customers.customer_id` | Acquired customer |
| `first_order_id` | `VARCHAR(16)` | YES | UNIQUE, FK → `orders.order_id` | First placed order (exact anchor for Order 1) |
| `acquisition_date` | `DATE` | NO | `2024-12-01`–`2026-11-30` | Date of first placed order (defines Cohort Month) |
| `acquisition_channel` | `VARCHAR(30)` | NO | `Meta`, `Google`, `Influencers`, `Affiliates`, `Organic/Direct` | Attributed acquisition channel |
| `campaign_id` | `VARCHAR(16)` | NO | FK → `marketing_campaigns.campaign_id` | Attributed campaign (`CMP_ORG` for organic) |
| `acquisition_sales_channel` | `VARCHAR(30)` | NO | `Website`, `Marketplace`, `Quick-Commerce` | Channel where Order 1 occurred |
| `attributed_cac` | `DECIMAL(10,2)` | NO | `>= 0.00` (`0.00` for Organic/Direct) | Allocated paid acquisition cost for this customer (INR) |
| `attribution_model` | `VARCHAR(30)` | NO | `Last-Click 7d`, `7d-Click 1d-View`, `UTM/Promo Code`, `Organic` | Attribution window used — documents bias! |
| `utm_source` | `VARCHAR(40)` | YES | e.g., `ig_paid`, `google_cpc`, `creator_yt` | Raw UTM tag (controlled nulls in raw CSV) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

---

## 4. Fact Tables

### 4.1 `orders`
- **Purpose:** Order-header transactions across Website, Marketplace, and Quick-Commerce.
- **Grain:** 1 row per placed/attempted order (`order_id`).
- **PK:** `order_id` | **FKs:** `customer_id → customers`, `campaign_id → marketing_campaigns` (nullable).

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `order_id` | `VARCHAR(16)` | NO | PK (e.g., `ORD0000001`) | Unique order identifier |
| `customer_id` | `VARCHAR(16)` | NO | FK → `customers.customer_id` | Ordering customer |
| `order_timestamp` | `DATETIME` | NO | `2024-12-01`–`2026-11-30 23:59:59` | Order placement timestamp |
| `order_date` | `DATE` | NO | `DATE(order_timestamp)` | Indexed calendar date |
| `sales_channel` | `VARCHAR(30)` | NO | `Website`, `Marketplace`, `Quick-Commerce` | Sales storefront |
| `campaign_id` | `VARCHAR(16)` | YES | FK → `marketing_campaigns.campaign_id` | Last-touch attributed campaign on this order |
| `payment_method` | `VARCHAR(20)` | NO | `UPI`, `Card`, `Wallet`, `NetBanking`, `COD` | Checkout payment mode (non-COD = Prepaid) |
| `order_status` | `VARCHAR(20)` | NO | `Completed`, `Returned`, `RTO`, `Cancelled`, `Payment Failed` | Lifecycle state (see Section 1 filter rule) |
| `discount_code` | `VARCHAR(30)` | YES | Coupon string or `NULL` | Applied promo code |
| `discount_type` | `VARCHAR(20)` | NO | `None`, `First-Order`, `Festive Sale`, `Bundle`, `Coupon`, `Clearance`, `Flash Sale` | Discount category for margin analysis |
| `gmv` | `DECIMAL(12,2)` | NO | `>= 0` | Order MRP total (incl. GST); reconciles to `order_items` |
| `discount_amount` | `DECIMAL(12,2)` | NO | `>= 0` and `<= gmv` | Total order discount (incl. GST) |
| `gross_revenue` | `DECIMAL(12,2)` | NO | `>= 0` (`gmv - discount_amount`) | Billed order total (incl. GST) |
| `gst_amount` | `DECIMAL(12,2)` | NO | `>= 0` | Total embedded GST output tax |
| `channel_fee` | `DECIMAL(10,2)` | NO | `>= 0` (`0.00` on Website) | Marketplace commission / Q-Comm platform margin |
| `packaging_cost` | `DECIMAL(10,2)` | NO | `>= 0` (`0.00` if not dispatched) | Secondary box, bubble wrap, insert card |
| `shipping_city` | `VARCHAR(60)` | YES | Indian cities (raw has variants) | Delivery city snapshot at order time |
| `shipping_state` | `VARCHAR(60)` | YES | Indian states/UTs | Delivery state snapshot |
| `shipping_city_tier` | `VARCHAR(10)` | NO | `Tier-1`, `Tier-2`, `Tier-3` | Delivery city tier |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.2 `order_items`
- **Purpose:** Line-item basket details enabling SKU profitability, Pareto, and market-basket co-purchase analysis.
- **Grain:** 1 row per `(order_id, product_id)` line item.
- **PK:** `order_item_id` | **Unique:** `(order_id, product_id)` | **FKs:** `order_id → orders`, `product_id → products`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `order_item_id` | `VARCHAR(20)` | NO | PK (e.g., `OI00000001`) | Unique line-item identifier |
| `order_id` | `VARCHAR(16)` | NO | FK → `orders.order_id` | Parent order |
| `product_id` | `VARCHAR(12)` | NO | FK → `products.product_id` | SKU purchased |
| `quantity` | `INT` | NO | `> 0` | Units ordered on this line |
| `unit_list_price` | `DECIMAL(10,2)` | NO | `> 0` | MRP snapshot (incl. GST) |
| `unit_cost` | `DECIMAL(10,2)` | NO | `> 0` | COGS snapshot (ex-GST) |
| `gst_rate` | `DECIMAL(5,4)` | NO | `0.0000`–`0.2800` | GST rate snapshot |
| `discount_amount` | `DECIMAL(10,2)` | NO | `>= 0` | Line discount (incl. GST) |
| `discount_pct` | `DECIMAL(6,4)` | NO | `0.0000`–`1.0000` | `discount_amount / (quantity * unit_list_price)` |
| `gross_line_amount` | `DECIMAL(12,2)` | NO | `>= 0` | `quantity * unit_list_price - discount_amount` (incl. GST) |
| `gst_amount` | `DECIMAL(12,2)` | NO | `>= 0` | Embedded GST on this line |
| `net_line_amount` | `DECIMAL(12,2)` | NO | `>= 0` | Placed Net Revenue ex-GST (`gross_line_amount / (1 + gst_rate)`) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.3 `marketing_spend`
- **Purpose:** Daily campaign-level ad spend, funnel metrics, and platform-reported (biased) conversions vs internal truth.
- **Grain:** 1 row per `(spend_date, campaign_id)`.
- **PK:** `spend_id` | **Unique:** `(spend_date, campaign_id)` | **FKs:** `campaign_id → marketing_campaigns`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `spend_id` | `VARCHAR(20)` | NO | PK (e.g., `MS000001`) | Unique spend record |
| `spend_date` | `DATE` | NO | `2024-12-01`–`2026-11-30` | Date spend occurred |
| `campaign_id` | `VARCHAR(16)` | NO | FK → `marketing_campaigns.campaign_id` | Campaign incurring spend |
| `channel` | `VARCHAR(30)` | NO | Matches `marketing_campaigns.channel` | Channel copy for quick aggregation (validated equal) |
| `spend` | `DECIMAL(12,2)` | NO | `>= 0` | Ad/creator/affiliate spend (INR, ex-GST assuming ITC claimed) |
| `impressions` | `INT` | NO | `>= 0` | Ad impressions / estimated creator views |
| `clicks` | `INT` | NO | `>= 0` and `<= impressions` | Link clicks (denominator for click-to-order CVR) |
| `platform_reported_conversions` | `INT` | NO | `>= 0` | Conversions claimed by ad platform (may over-count vs DB!) |
| `platform_reported_revenue` | `DECIMAL(14,2)` | NO | `>= 0` | Revenue claimed by ad platform (illustrates attribution inflation!) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.4 `deliveries`
- **Purpose:** Shipment execution, SLA timeliness, RTO outcomes, and **all** courier freight (forward + reverse).
- **Grain:** 1 row per dispatched order (`order_id`).
- **PK:** `delivery_id` | **Unique FK:** `order_id → orders`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `delivery_id` | `VARCHAR(16)` | NO | PK (e.g., `DEL0000001`) | Unique shipment identifier |
| `order_id` | `VARCHAR(16)` | NO | UNIQUE, FK → `orders.order_id` | Dispatched order |
| `courier_partner` | `VARCHAR(30)` | NO | `Delhivery`, `BlueDart`, `Xpressbees`, `Ecom Express`, `Platform Fulfilled`, `Dark Store` | Fulfilment carrier |
| `shipping_zone` | `VARCHAR(20)` | NO | `Local`, `Regional`, `Metro`, `Rest of India`, `Northeast/JK` | Indian courier zone slab |
| `dispatch_date` | `DATE` | NO | `>= order_date` | Handover date to courier |
| `promised_delivery_date` | `DATE` | NO | `>= dispatch_date` | SLA ETA shown to customer |
| `actual_delivery_date` | `DATE` | YES | `>= dispatch_date` (NULL if RTO/Lost/In Transit) | Delivered date |
| `delivery_status` | `VARCHAR(20)` | NO | `Delivered`, `RTO`, `Lost in Transit`, `In Transit` | Final logistics outcome |
| `rto_reason` | `VARCHAR(60)` | YES | `Customer Refused COD`, `Fake/Incomplete Address`, `Customer Unavailable`, `Unreachable Phone`, `Duplicate Order`, `NULL` | Reason if `delivery_status = 'RTO'` |
| `shipping_cost` | `DECIMAL(10,2)` | NO | `>= 0` | Forward courier / inward pallet freight (INR, ex-GST) |
| `reverse_shipping_cost` | `DECIMAL(10,2)` | NO | `>= 0` | Reverse courier freight (RTO return OR customer-return pickup) |
| `weight_grams` | `INT` | NO | `> 0` | Billed parcel weight incl. box |
| `is_late` | `TINYINT(1)` | YES | `0`, `1`, `NULL` | `1` if `actual_delivery_date > promised_delivery_date` |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.5 `returns`
- **Purpose:** Post-delivery customer return requests, SKU quality reasons, and Credit Note refund amounts.
- **Grain:** 1 row per returned order item (or goodwill refund) (`return_id`).
- **PK:** `return_id` | **FKs:** `order_id → orders`, `order_item_id → order_items` (nullable for goodwill refunds), `product_id → products`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `return_id` | `VARCHAR(16)` | NO | PK (e.g., `RET0000001`) | Unique return identifier |
| `order_id` | `VARCHAR(16)` | NO | FK → `orders.order_id` | Parent order |
| `order_item_id` | `VARCHAR(20)` | YES | FK → `order_items.order_item_id` | Returned line (`NULL` only for goodwill refunds) |
| `product_id` | `VARCHAR(12)` | NO | FK → `products.product_id` | Returned SKU |
| `return_request_date` | `DATE` | NO | Typically `>= actual_delivery_date` | Date return initiated |
| `refund_date` | `DATE` | YES | `>= return_request_date` | Date refund processed (`NULL` if rejected/pending) |
| `returned_quantity` | `INT` | NO | `> 0` | Units returned (`0` allowed only? No, keep `>= 1` for returned items; goodwill refund ties to 1 unit) |
| `return_reason` | `VARCHAR(60)` | NO | `Allergic Reaction / Skin Issue`, `Damaged / Leaked Bottle`, `Wrong Product Sent`, `Pump / Packaging Defect`, `Did Not Like Texture/Fragrance`, `Expired / Near Expiry`, `Changed Mind`, `Goodwill Partial Refund` | Root-cause reason |
| `refund_amount` | `DECIMAL(12,2)` | NO | `>= 0` (`<= order_item.gross_line_amount`) | Amount refunded incl. GST (reversed via Credit Note) |
| `is_resalable` | `TINYINT(1)` | NO | `0`, `1` (baseline `0`) | `0` = opened skincare destroyed; `1` = rare sealed wrong-item return |
| `return_status` | `VARCHAR(30)` | NO | `Refunded`, `Approved`, `Rejected`, `Goodwill Refund No Return` | Processing status |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.6 `payment_transactions`
- **Purpose:** Cash-flow ledger capturing charges, COD collections, refunds, failed attempts, gateway fees, and settlement lag.
- **Grain:** 1 row per payment event (`transaction_id`).
- **PK:** `transaction_id` | **FKs:** `order_id → orders`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `transaction_id` | `VARCHAR(20)` | NO | PK (e.g., `PAY00000001`) | Unique payment event ID |
| `order_id` | `VARCHAR(16)` | NO | FK → `orders.order_id` | Associated order |
| `transaction_date` | `DATETIME` | NO | Valid timestamp | Event timestamp |
| `transaction_type` | `VARCHAR(20)` | NO | `Charge`, `COD Collection`, `Refund`, `Failed Attempt` | Event direction (positive `amount` avoids sign bugs) |
| `payment_method` | `VARCHAR(20)` | NO | `UPI`, `Card`, `Wallet`, `NetBanking`, `COD` | Tender type |
| `payment_gateway` | `VARCHAR(30)` | NO | `Razorpay`, `Cashfree`, `COD-3PL`, `Marketplace Settlement`, `QComm B2B` | Processor / settlement rail |
| `amount` | `DECIMAL(12,2)` | NO | `>= 0` | Transaction value (INR, incl. GST) |
| `gateway_fee` | `DECIMAL(10,2)` | NO | `>= 0` | PG % or COD handling fee (ex-GST, non-refundable) |
| `transaction_status` | `VARCHAR(20)` | NO | `Success`, `Failed`, `Pending` | Settlement state |
| `settlement_date` | `DATE` | YES | `>= DATE(transaction_date)` | Cash-in-bank date (T+2 Website, T+14 Mkt, T+30 Q-Comm) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.7 `inventory`
- **Purpose:** Monthly warehouse/pool stock balances, stockout days, damage/expiry write-offs, and inventory valuation.
- **Grain:** 1 row per `(snapshot_month, product_id, warehouse)`.
- **PK:** `inventory_id` | **Unique:** `(snapshot_month, product_id, warehouse)` | **FKs:** `product_id → products`.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `inventory_id` | `VARCHAR(20)` | NO | PK (e.g., `INV000001`) | Unique snapshot row |
| `snapshot_month` | `DATE` | NO | First of month (`YYYY-MM-01`) | Reporting month |
| `product_id` | `VARCHAR(12)` | NO | FK → `products.product_id` | SKU |
| `warehouse` | `VARCHAR(30)` | NO | `Mumbai Central`, `Delhi Hub`, `QComm Pool` | Fulfilment node |
| `opening_stock` | `INT` | NO | `>= 0` | Units at month start |
| `units_received` | `INT` | NO | `>= 0` | Replenished units manufactured/inwarded |
| `units_sold` | `INT` | NO | `>= 0` | Units dispatched/sold |
| `units_returned_resalable` | `INT` | NO | `>= 0` | Sealed RTO units restocked |
| `units_damaged_expired` | `INT` | NO | `>= 0` | Transit damage + shelf-life expiry write-offs |
| `closing_stock` | `INT` | NO | `>= 0` | `opening + received - sold + returned_resalable - damaged_expired` |
| `stockout_days` | `INT` | NO | `0`–`31` | Days SKU was out of stock in node |
| `inventory_value_cost` | `DECIMAL(14,2)` | NO | `>= 0` | `closing_stock * products.unit_cost` (INR) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |

### 4.8 `operating_costs`
- **Purpose:** Monthly fixed corporate & operational overheads used to derive Operating Profit and Break-Even Point.
- **Grain:** 1 row per `(cost_month, cost_category, cost_subcategory)`.
- **PK:** `cost_id` | **Unique:** `(cost_month, cost_category, cost_subcategory)` | **FKs:** None.

| Column | Type | Nullable | Allowed Values / Constraint | Business Meaning |
|---|---|---|---|---|
| `cost_id` | `VARCHAR(16)` | NO | PK (e.g., `OPX00001`) | Unique overhead line |
| `cost_month` | `DATE` | NO | First of month (`YYYY-MM-01`) | Reporting month |
| `cost_category` | `VARCHAR(40)` | NO | `Salaries`, `Rent & Warehousing`, `Software & SaaS`, `Agency & Creative Retainers`, `Legal, Audit & Compliance`, `Other Overhead` | P&L overhead bucket |
| `cost_subcategory` | `VARCHAR(60)` | NO | Sub-line label | Granular cost centre (e.g., `Ops & Warehouse Staff`) |
| `cost_type` | `VARCHAR(15)` | NO | `Fixed` | Fixed classification (matches KPI formula `cost_type = 'Fixed'`) |
| `amount` | `DECIMAL(14,2)` | NO | `>= 0` | Monthly expense (INR, ex-GST) |
| `notes` | `VARCHAR(200)` | YES | Free text | Explains step-changes (e.g., new warehouse lease, hiring wave) |
| `is_synthetic` | `TINYINT(1)` | NO | `1` | Synthetic-data flag |
