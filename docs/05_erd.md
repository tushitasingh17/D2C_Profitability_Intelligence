# Entity-Relationship Diagram (ERD) — Velora Beauty (`velora_bi`)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Relational ERD for the 12-table MySQL 8.0 schema defined in [sql/schema.sql](../sql/schema.sql) and [03_schema.md](03_schema.md).

---

## Mermaid ERD

```mermaid
erDiagram
    CUSTOMERS ||--|| CUSTOMER_ACQUISITION : "acquired_via (1:1)"
    CUSTOMERS ||--o{ ORDERS : "places (1:N)"
    MARKETING_CAMPAIGNS ||--o{ CUSTOMER_ACQUISITION : "acquires (1:N)"
    MARKETING_CAMPAIGNS ||--o{ ORDERS : "last_touch_attr (0..1:N)"
    MARKETING_CAMPAIGNS ||--o{ MARKETING_SPEND : "incurs (1:N)"
    ORDERS ||--o| CUSTOMER_ACQUISITION : "first_order (1:0..1)"
    ORDERS ||--|{ ORDER_ITEMS : "contains (1:N)"
    ORDERS ||--o| DELIVERIES : "dispatched_as (1:0..1)"
    ORDERS ||--o{ RETURNS : "has_returns (1:0..N)"
    ORDERS ||--o{ PAYMENT_TRANSACTIONS : "settled_by (1:N)"
    PRODUCTS ||--o{ ORDER_ITEMS : "sold_in (1:N)"
    PRODUCTS ||--o{ RETURNS : "returned_in (1:0..N)"
    PRODUCTS ||--o{ INVENTORY : "stocked_as (1:N)"
    ORDER_ITEMS ||--o| RETURNS : "item_returned (1:0..1)"

    CUSTOMERS {
        varchar customer_id PK
        date signup_date
        varchar age_group
        varchar gender
        varchar city
        varchar state
        varchar city_tier
        varchar pincode
        tinyint is_email_opted_in
    }

    CUSTOMER_ACQUISITION {
        varchar customer_id PK, FK
        varchar first_order_id UK, FK
        date acquisition_date
        varchar acquisition_channel
        varchar campaign_id FK
        varchar acquisition_sales_channel
        decimal attributed_cac
        varchar attribution_model
        varchar utm_source
    }

    MARKETING_CAMPAIGNS {
        varchar campaign_id PK
        varchar campaign_name
        varchar channel
        varchar sales_channel_target
        varchar objective
        varchar target_segment
        date start_date
        date end_date
        tinyint is_discount_led
        varchar promo_code
    }

    MARKETING_SPEND {
        varchar spend_id PK
        date spend_date
        varchar campaign_id FK
        varchar channel
        decimal spend
        int impressions
        int clicks
        int platform_reported_conversions
        decimal platform_reported_revenue
    }

    PRODUCTS {
        varchar product_id PK
        varchar sku_code UK
        varchar product_name
        varchar category
        varchar sub_category
        int pack_size_ml_g
        decimal list_price
        decimal unit_cost
        decimal gst_rate
        decimal rto_resalable_pct
        decimal return_resalable_pct
        int weight_grams
        date launch_date
        tinyint is_active
    }

    ORDERS {
        varchar order_id PK
        varchar customer_id FK
        datetime order_timestamp
        date order_date
        varchar sales_channel
        varchar campaign_id FK
        varchar payment_method
        varchar order_status
        varchar discount_code
        varchar discount_type
        decimal gmv
        decimal discount_amount
        decimal gross_revenue
        decimal gst_amount
        decimal channel_fee
        decimal packaging_cost
        varchar shipping_city
        varchar shipping_state
        varchar shipping_city_tier
    }

    ORDER_ITEMS {
        varchar order_item_id PK
        varchar order_id FK
        varchar product_id FK
        int quantity
        decimal unit_list_price
        decimal unit_cost
        decimal gst_rate
        decimal discount_amount
        decimal discount_pct
        decimal gross_line_amount
        decimal gst_amount
        decimal net_line_amount
    }

    DELIVERIES {
        varchar delivery_id PK
        varchar order_id UK, FK
        varchar courier_partner
        varchar shipping_zone
        date dispatch_date
        date promised_delivery_date
        date actual_delivery_date
        varchar delivery_status
        varchar rto_reason
        decimal shipping_cost
        decimal reverse_shipping_cost
        int weight_grams
        tinyint is_late
    }

    RETURNS {
        varchar return_id PK
        varchar order_id FK
        varchar order_item_id FK
        varchar product_id FK
        date return_request_date
        date refund_date
        int returned_quantity
        varchar return_reason
        decimal refund_amount
        tinyint is_resalable
        varchar return_status
    }

    PAYMENT_TRANSACTIONS {
        varchar transaction_id PK
        varchar order_id FK
        datetime transaction_date
        varchar transaction_type
        varchar payment_method
        varchar payment_gateway
        decimal amount
        decimal gateway_fee
        varchar transaction_status
        date settlement_date
    }

    INVENTORY {
        varchar inventory_id PK
        date snapshot_month
        varchar product_id FK
        varchar warehouse
        int opening_stock
        int units_received
        int units_sold
        int units_returned_resalable
        int units_damaged_expired
        int closing_stock
        int stockout_days
        decimal inventory_value_cost
    }

    OPERATING_COSTS {
        varchar cost_id PK
        date cost_month
        varchar cost_category
        varchar cost_subcategory
        varchar cost_type
        decimal amount
        varchar notes
    }
```

---

## Relationship & Fan-Out Risk Notes

| Relationship | Cardinality | Join Key | Fan-Out Warning (for Module 5 SQL & Module 8 Power BI) |
|---|---|---|---|
| `customers` → `orders` | `1 : N` | `customer_id` | Safe when aggregating `orders` alone. |
| `orders` → `order_items` | `1 : N` | `order_id` | Joining `orders` + `order_items` **multiplies order-header columns** (`channel_fee`, `packaging_cost`, `gross_revenue`)! Aggregate each grain first in CTEs. |
| `orders` → `deliveries` | `1 : 0..1` | `order_id` | Safe 1:1 (only dispatched orders exist in `deliveries`). Use `LEFT JOIN` to keep cancelled/failed orders if auditing them. |
| `orders` → `returns` | `1 : 0..N` | `order_id` | Joining `order_items` **and** `returns` directly on `order_id` creates a **Cartesian product**! Join returns on `order_item_id` or pre-aggregate per `order_id`. |
| `orders` → `payment_transactions` | `1 : N` | `order_id` | Orders with a failed attempt + charge + refund have **3 rows**! Pre-aggregate `SUM(gateway_fee)` per `order_id` before joining to `orders`. |
| `marketing_campaigns` → `marketing_spend` | `1 : N` | `campaign_id` | **Never** join `marketing_spend` directly to `order_items` on `campaign_id` (massive N×M fan-out!). Allocate at `(month, channel)` grain per `D-006`. |
| `operating_costs` | Standalone | `cost_month` | Monthly grain; join only to monthly P&L CTEs (never to order rows!). |
