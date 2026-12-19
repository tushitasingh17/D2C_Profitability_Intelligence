# Data Dictionary — Velora Beauty (`velora_bi`)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Human-readable summary of [04_data_dictionary.csv](04_data_dictionary.csv) (12 tables, **147 columns total**). Exact constraints live in [sql/schema.sql](../sql/schema.sql) and full table notes in [03_schema.md](03_schema.md).

## Summary Table

| # | Table | Type | Grain | Key(s) | Cols | Planned Rows (Module 3) |
|---:|---|---|---|---|---:|---:|
| 1 | `products` | Dimension | 1 row per SKU | PK: `product_id`, UQ: `sku_code` | 15 | 36 |
| 2 | `marketing_campaigns` | Dimension | 1 row per campaign | PK: `campaign_id` | 11 | ~45 (+ `CMP_ORG`) |
| 3 | `customers` | Dimension | 1 row per customer | PK: `customer_id` | 10 | ~32,000 |
| 4 | `customer_acquisition` | Bridge/Fact | 1 row per acquired customer | PK/FK: `customer_id`, UQ/FK: `first_order_id` | 10 | ~32,000 |
| 5 | `orders` | Fact | 1 row per order | PK: `order_id` | 20 | ~105,000 |
| 6 | `order_items` | Fact | 1 row per `(order_id, product_id)` | PK: `order_item_id`, UQ: `(order_id, product_id)` | 13 | ~200,000 |
| 7 | `marketing_spend` | Fact | 1 row per `(spend_date, campaign_id)` | PK: `spend_id`, UQ: `(spend_date, campaign_id)` | 10 | ~14,000 |
| 8 | `deliveries` | Fact | 1 row per dispatched order | PK: `delivery_id`, UQ/FK: `order_id` | 14 | ~100,000 |
| 9 | `returns` | Fact | 1 row per returned line / goodwill refund | PK: `return_id` | 12 | ~5,500 |
| 10 | `payment_transactions` | Fact | 1 row per payment/refund event | PK: `transaction_id` | 11 | ~120,000 |
| 11 | `inventory` | Fact | 1 row per `(snapshot_month, product_id, warehouse)` | PK: `inventory_id`, UQ: `(month, product, wh)` | 13 | ~2,600 |
| 12 | `operating_costs` | Fact | 1 row per `(cost_month, category, subcategory)` | PK: `cost_id`, UQ: `(month, cat, subcat)` | 8 | ~264 |

*(Total: 147 columns. Refer to [04_data_dictionary.csv](04_data_dictionary.csv) for machine-readable filtering in Excel/Python.)*

## Key Conventions Quick Reference

- **Money columns (`DECIMAL`):** All values in **INR (`₹`)**.
  - **GST-inclusive:** `products.list_price`, `orders.gmv`, `orders.discount_amount`, `orders.gross_revenue`, `order_items.unit_list_price`, `order_items.discount_amount`, `order_items.gross_line_amount`, `returns.refund_amount`, `payment_transactions.amount`, `marketing_spend.platform_reported_revenue`.
  - **GST-exclusive:** `products.unit_cost`, `order_items.unit_cost`, `order_items.net_line_amount`, `orders.channel_fee`, `orders.packaging_cost`, `deliveries.shipping_cost`, `deliveries.reverse_shipping_cost`, `payment_transactions.gateway_fee`, `marketing_spend.spend`, `operating_costs.amount`, `inventory.inventory_value_cost`.
- **Rates (`DECIMAL(5,4)` / `DECIMAL(6,4)`):** Stored as fractions (`0.1800` = 18%, `0.8500` = 85%).
- **Boolean flags (`TINYINT(1)`):** `0` = No / False, `1` = Yes / True (`is_synthetic` is always `1`).
- **Controlled raw DQ columns:** See column `dq_notes` in [04_data_dictionary.csv](04_data_dictionary.csv) for the exact columns that receive controlled noise in Module 3 Stage G (e.g., `customers.city`, `orders.shipping_city`, `order_items` duplicates, `deliveries.actual_delivery_date`, `returns.return_request_date`).

## Column-Level Lookup Guide

- **Need pricing/COGS/GST?** → `products` (current) or `order_items` (historical order-time snapshot)
- **Need revenue & discounts?** → `orders` (header) and `order_items` (SKU grain; reconcile totals!)
- **Need channel & customer cohort?** → `customer_acquisition` (`acquisition_date`, `acquisition_channel`, `attributed_cac`)
- **Need RTO & courier freight?** → `deliveries` (`delivery_status`, `shipping_cost`, `reverse_shipping_cost`, `rto_reason`)
- **Need post-delivery returns & defects?** → `returns` (`return_reason`, `refund_amount`, `is_resalable`)
- **Need PG fees & settlement cash timing?** → `payment_transactions` (`gateway_fee`, `settlement_date`, `transaction_status`)
- **Need ad spend & attribution bias?** → `marketing_spend` (`spend`, `clicks`, `platform_reported_revenue`)
- **Need stockouts & expiry?** → `inventory` (`stockout_days`, `units_damaged_expired`, `closing_stock`)
- **Need fixed overheads & break-even?** → `operating_costs` (`cost_type = 'Fixed'`, `amount`)
