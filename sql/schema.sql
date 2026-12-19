-- ============================================================================
-- Velora Beauty: D2C BI & Profitability Engine — Schema DDL (MySQL 8.0+)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS.
-- Target engine: MySQL 8.0+ (InnoDB, utf8mb4) — see docs/decision_log.md D-002, D-011
-- Window: 2024-12-01 to 2026-11-30 (24 complete months)
-- NOTE: Load tables in the exact order defined below to satisfy foreign keys.
--       Raw CSVs with controlled DQ anomalies must be cleaned before strict load.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS velora_bi
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE velora_bi;

-- ----------------------------------------------------------------------------
-- 1. products (Dimension) — Grain: 1 row per SKU
-- ----------------------------------------------------------------------------
CREATE TABLE products (
    product_id           VARCHAR(12)    NOT NULL,
    sku_code             VARCHAR(32)    NOT NULL,
    product_name         VARCHAR(120)   NOT NULL,
    category             VARCHAR(30)    NOT NULL,
    sub_category         VARCHAR(40)    NOT NULL,
    pack_size_ml_g       INT            NOT NULL,
    list_price           DECIMAL(10,2)  NOT NULL,
    unit_cost            DECIMAL(10,2)  NOT NULL,
    gst_rate             DECIMAL(5,4)   NOT NULL DEFAULT 0.1800,
    rto_resalable_pct    DECIMAL(5,4)   NOT NULL DEFAULT 0.8500,
    return_resalable_pct DECIMAL(5,4)   NOT NULL DEFAULT 0.0000,
    weight_grams         INT            NOT NULL,
    launch_date          DATE           NOT NULL,
    is_active            TINYINT(1)     NOT NULL DEFAULT 1,
    is_synthetic         TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_products PRIMARY KEY (product_id),
    CONSTRAINT uq_products_sku UNIQUE (sku_code),
    CONSTRAINT chk_products_category CHECK (
        category IN ('Cleansers', 'Serums', 'Moisturizers', 'Sunscreens', 'Toners')
    ),
    CONSTRAINT chk_products_pack CHECK (pack_size_ml_g > 0),
    CONSTRAINT chk_products_price CHECK (list_price > 0 AND unit_cost > 0 AND unit_cost < list_price),
    CONSTRAINT chk_products_gst CHECK (gst_rate BETWEEN 0.0000 AND 0.2800),
    CONSTRAINT chk_products_recovery CHECK (
        rto_resalable_pct BETWEEN 0.0000 AND 1.0000
        AND return_resalable_pct BETWEEN 0.0000 AND 1.0000
    ),
    CONSTRAINT chk_products_weight CHECK (weight_grams > 0),
    CONSTRAINT chk_products_flags CHECK (is_active IN (0, 1) AND is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_products_category ON products (category, is_active);

-- ----------------------------------------------------------------------------
-- 2. marketing_campaigns (Dimension) — Grain: 1 row per campaign (+ CMP_ORG)
-- ----------------------------------------------------------------------------
CREATE TABLE marketing_campaigns (
    campaign_id          VARCHAR(16)    NOT NULL,
    campaign_name        VARCHAR(120)   NOT NULL,
    channel              VARCHAR(30)    NOT NULL,
    sales_channel_target VARCHAR(30)    NOT NULL,
    objective            VARCHAR(30)    NOT NULL,
    target_segment       VARCHAR(40)    NOT NULL,
    start_date           DATE           NOT NULL,
    end_date             DATE           NULL,
    is_discount_led      TINYINT(1)     NOT NULL DEFAULT 0,
    promo_code           VARCHAR(30)    NULL,
    is_synthetic         TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_marketing_campaigns PRIMARY KEY (campaign_id),
    CONSTRAINT chk_mc_channel CHECK (
        channel IN ('Meta', 'Google', 'Influencers', 'Affiliates', 'Organic/Direct')
    ),
    CONSTRAINT chk_mc_sales_target CHECK (
        sales_channel_target IN ('Website', 'Marketplace', 'Quick-Commerce', 'All')
    ),
    CONSTRAINT chk_mc_objective CHECK (
        objective IN (
            'Prospecting', 'Retargeting', 'Brand Search', 'Non-Brand Search',
            'Festive Promo', 'Creator Drop', 'Affiliate', 'QComm Visibility', 'Organic'
        )
    ),
    CONSTRAINT chk_mc_dates CHECK (end_date IS NULL OR end_date >= start_date),
    CONSTRAINT chk_mc_flags CHECK (is_discount_led IN (0, 1) AND is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_mc_channel ON marketing_campaigns (channel, start_date);

-- ----------------------------------------------------------------------------
-- 3. customers (Dimension) — Grain: 1 row per unique customer
-- ----------------------------------------------------------------------------
CREATE TABLE customers (
    customer_id        VARCHAR(16)    NOT NULL,
    signup_date        DATE           NOT NULL,
    age_group          VARCHAR(16)    NULL,
    gender             VARCHAR(20)    NULL,
    city               VARCHAR(60)    NULL,
    state              VARCHAR(60)    NULL,
    city_tier          VARCHAR(10)    NOT NULL,
    pincode            VARCHAR(10)    NULL,
    is_email_opted_in  TINYINT(1)     NOT NULL DEFAULT 1,
    is_synthetic       TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_customers PRIMARY KEY (customer_id),
    CONSTRAINT chk_customers_age CHECK (
        age_group IS NULL OR age_group IN ('18-24', '25-30', '31-35', '36+')
    ),
    CONSTRAINT chk_customers_gender CHECK (
        gender IS NULL OR gender IN ('Female', 'Male', 'Non-Binary', 'Prefer not to say')
    ),
    CONSTRAINT chk_customers_tier CHECK (city_tier IN ('Tier-1', 'Tier-2', 'Tier-3')),
    CONSTRAINT chk_customers_flags CHECK (is_email_opted_in IN (0, 1) AND is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_customers_tier_city ON customers (city_tier, state, city);
CREATE INDEX idx_customers_signup ON customers (signup_date);

-- ----------------------------------------------------------------------------
-- 4. orders (Fact) — Grain: 1 row per order header
-- ----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id           VARCHAR(16)    NOT NULL,
    customer_id        VARCHAR(16)    NOT NULL,
    order_timestamp    DATETIME       NOT NULL,
    order_date         DATE           NOT NULL,
    sales_channel      VARCHAR(30)    NOT NULL,
    campaign_id        VARCHAR(16)    NULL,
    payment_method     VARCHAR(20)    NOT NULL,
    order_status       VARCHAR(20)    NOT NULL,
    discount_code      VARCHAR(30)    NULL,
    discount_type      VARCHAR(20)    NOT NULL DEFAULT 'None',
    gmv                DECIMAL(12,2)  NOT NULL,
    discount_amount    DECIMAL(12,2)  NOT NULL DEFAULT 0.00,
    gross_revenue      DECIMAL(12,2)  NOT NULL,
    gst_amount         DECIMAL(12,2)  NOT NULL,
    channel_fee        DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    packaging_cost     DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    shipping_city      VARCHAR(60)    NULL,
    shipping_state     VARCHAR(60)    NULL,
    shipping_city_tier VARCHAR(10)    NOT NULL,
    is_synthetic       TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_orders PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    CONSTRAINT fk_orders_campaign FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns (campaign_id),
    CONSTRAINT chk_orders_sales_ch CHECK (
        sales_channel IN ('Website', 'Marketplace', 'Quick-Commerce')
    ),
    CONSTRAINT chk_orders_payment CHECK (
        payment_method IN ('UPI', 'Card', 'Wallet', 'NetBanking', 'COD')
    ),
    CONSTRAINT chk_orders_status CHECK (
        order_status IN ('Completed', 'Returned', 'RTO', 'Cancelled', 'Payment Failed')
    ),
    CONSTRAINT chk_orders_disc_type CHECK (
        discount_type IN ('None', 'First-Order', 'Festive Sale', 'Bundle', 'Coupon', 'Clearance', 'Flash Sale')
    ),
    CONSTRAINT chk_orders_tier CHECK (shipping_city_tier IN ('Tier-1', 'Tier-2', 'Tier-3')),
    CONSTRAINT chk_orders_amounts CHECK (
        gmv >= 0 AND discount_amount >= 0 AND discount_amount <= gmv
        AND gross_revenue >= 0 AND gst_amount >= 0
        AND channel_fee >= 0 AND packaging_cost >= 0
    ),
    CONSTRAINT chk_orders_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_orders_customer_date ON orders (customer_id, order_date);
CREATE INDEX idx_orders_date_channel ON orders (order_date, sales_channel, order_status);
CREATE INDEX idx_orders_campaign ON orders (campaign_id);
CREATE INDEX idx_orders_city_payment ON orders (shipping_city_tier, shipping_city, payment_method);

-- ----------------------------------------------------------------------------
-- 5. customer_acquisition (Bridge / Fact) — Grain: 1 row per acquired customer
-- ----------------------------------------------------------------------------
CREATE TABLE customer_acquisition (
    customer_id               VARCHAR(16)    NOT NULL,
    first_order_id            VARCHAR(16)    NULL,
    acquisition_date          DATE           NOT NULL,
    acquisition_channel       VARCHAR(30)    NOT NULL,
    campaign_id               VARCHAR(16)    NOT NULL,
    acquisition_sales_channel VARCHAR(30)    NOT NULL,
    attributed_cac            DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    attribution_model         VARCHAR(30)    NOT NULL DEFAULT 'Last-Click 7d',
    utm_source                VARCHAR(40)    NULL,
    is_synthetic              TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_customer_acquisition PRIMARY KEY (customer_id),
    CONSTRAINT uq_ca_first_order UNIQUE (first_order_id),
    CONSTRAINT fk_ca_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    CONSTRAINT fk_ca_first_order FOREIGN KEY (first_order_id) REFERENCES orders (order_id),
    CONSTRAINT fk_ca_campaign FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns (campaign_id),
    CONSTRAINT chk_ca_channel CHECK (
        acquisition_channel IN ('Meta', 'Google', 'Influencers', 'Affiliates', 'Organic/Direct')
    ),
    CONSTRAINT chk_ca_sales_ch CHECK (
        acquisition_sales_channel IN ('Website', 'Marketplace', 'Quick-Commerce')
    ),
    CONSTRAINT chk_ca_attr_model CHECK (
        attribution_model IN ('Last-Click 7d', '7d-Click 1d-View', 'UTM/Promo Code', 'Organic')
    ),
    CONSTRAINT chk_ca_cac CHECK (attributed_cac >= 0),
    CONSTRAINT chk_ca_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_ca_acq_date_channel ON customer_acquisition (acquisition_date, acquisition_channel);
CREATE INDEX idx_ca_campaign ON customer_acquisition (campaign_id);

-- ----------------------------------------------------------------------------
-- 6. order_items (Fact) — Grain: 1 row per (order_id, product_id)
-- ----------------------------------------------------------------------------
CREATE TABLE order_items (
    order_item_id     VARCHAR(20)    NOT NULL,
    order_id          VARCHAR(16)    NOT NULL,
    product_id        VARCHAR(12)    NOT NULL,
    quantity          INT            NOT NULL,
    unit_list_price   DECIMAL(10,2)  NOT NULL,
    unit_cost         DECIMAL(10,2)  NOT NULL,
    gst_rate          DECIMAL(5,4)   NOT NULL,
    discount_amount   DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    discount_pct      DECIMAL(6,4)   NOT NULL DEFAULT 0.0000,
    gross_line_amount DECIMAL(12,2)  NOT NULL,
    gst_amount        DECIMAL(12,2)  NOT NULL,
    net_line_amount   DECIMAL(12,2)  NOT NULL,
    is_synthetic      TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_order_items PRIMARY KEY (order_item_id),
    CONSTRAINT uq_oi_order_product UNIQUE (order_id, product_id),
    CONSTRAINT fk_oi_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT fk_oi_product FOREIGN KEY (product_id) REFERENCES products (product_id),
    CONSTRAINT chk_oi_qty CHECK (quantity > 0),
    CONSTRAINT chk_oi_amounts CHECK (
        unit_list_price > 0 AND unit_cost > 0
        AND gst_rate BETWEEN 0.0000 AND 0.2800
        AND discount_amount >= 0
        AND discount_pct BETWEEN 0.0000 AND 1.0000
        AND gross_line_amount >= 0 AND gst_amount >= 0 AND net_line_amount >= 0
    ),
    CONSTRAINT chk_oi_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_oi_order ON order_items (order_id);
CREATE INDEX idx_oi_product ON order_items (product_id);

-- ----------------------------------------------------------------------------
-- 7. marketing_spend (Fact) — Grain: 1 row per (spend_date, campaign_id)
-- ----------------------------------------------------------------------------
CREATE TABLE marketing_spend (
    spend_id                      VARCHAR(20)    NOT NULL,
    spend_date                    DATE           NOT NULL,
    campaign_id                   VARCHAR(16)    NOT NULL,
    channel                       VARCHAR(30)    NOT NULL,
    spend                         DECIMAL(12,2)  NOT NULL,
    impressions                   INT            NOT NULL DEFAULT 0,
    clicks                        INT            NOT NULL DEFAULT 0,
    platform_reported_conversions INT            NOT NULL DEFAULT 0,
    platform_reported_revenue     DECIMAL(14,2)  NOT NULL DEFAULT 0.00,
    is_synthetic                  TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_marketing_spend PRIMARY KEY (spend_id),
    CONSTRAINT uq_ms_date_campaign UNIQUE (spend_date, campaign_id),
    CONSTRAINT fk_ms_campaign FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns (campaign_id),
    CONSTRAINT chk_ms_channel CHECK (
        channel IN ('Meta', 'Google', 'Influencers', 'Affiliates', 'Organic/Direct')
    ),
    CONSTRAINT chk_ms_metrics CHECK (
        spend >= 0 AND impressions >= 0 AND clicks >= 0 AND clicks <= impressions
        AND platform_reported_conversions >= 0 AND platform_reported_revenue >= 0
    ),
    CONSTRAINT chk_ms_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_ms_date_channel ON marketing_spend (spend_date, channel);

-- ----------------------------------------------------------------------------
-- 8. deliveries (Fact) — Grain: 1 row per dispatched order
-- ----------------------------------------------------------------------------
CREATE TABLE deliveries (
    delivery_id            VARCHAR(16)    NOT NULL,
    order_id               VARCHAR(16)    NOT NULL,
    courier_partner        VARCHAR(30)    NOT NULL,
    shipping_zone          VARCHAR(20)    NOT NULL,
    dispatch_date          DATE           NOT NULL,
    promised_delivery_date DATE           NOT NULL,
    actual_delivery_date   DATE           NULL,
    delivery_status        VARCHAR(20)    NOT NULL,
    rto_reason             VARCHAR(60)    NULL,
    shipping_cost          DECIMAL(10,2)  NOT NULL,
    reverse_shipping_cost  DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    weight_grams           INT            NOT NULL,
    is_late                TINYINT(1)     NULL,
    is_synthetic           TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_deliveries PRIMARY KEY (delivery_id),
    CONSTRAINT uq_deliveries_order UNIQUE (order_id),
    CONSTRAINT fk_deliveries_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT chk_del_courier CHECK (
        courier_partner IN (
            'Delhivery', 'BlueDart', 'Xpressbees', 'Ecom Express',
            'Platform Fulfilled', 'Dark Store'
        )
    ),
    CONSTRAINT chk_del_zone CHECK (
        shipping_zone IN ('Local', 'Regional', 'Metro', 'Rest of India', 'Northeast/JK')
    ),
    CONSTRAINT chk_del_status CHECK (
        delivery_status IN ('Delivered', 'RTO', 'Lost in Transit', 'In Transit')
    ),
    CONSTRAINT chk_del_dates CHECK (
        promised_delivery_date >= dispatch_date
        AND (actual_delivery_date IS NULL OR actual_delivery_date >= dispatch_date)
    ),
    CONSTRAINT chk_del_costs CHECK (
        shipping_cost >= 0 AND reverse_shipping_cost >= 0 AND weight_grams > 0
    ),
    CONSTRAINT chk_del_flags CHECK ((is_late IS NULL OR is_late IN (0, 1)) AND is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_del_status_zone ON deliveries (delivery_status, shipping_zone);
CREATE INDEX idx_del_courier ON deliveries (courier_partner, dispatch_date);

-- ----------------------------------------------------------------------------
-- 9. returns (Fact) — Grain: 1 row per returned line item / goodwill refund
-- ----------------------------------------------------------------------------
CREATE TABLE returns (
    return_id           VARCHAR(16)    NOT NULL,
    order_id            VARCHAR(16)    NOT NULL,
    order_item_id       VARCHAR(20)    NULL,
    product_id          VARCHAR(12)    NOT NULL,
    return_request_date DATE           NOT NULL,
    refund_date         DATE           NULL,
    returned_quantity   INT            NOT NULL,
    return_reason       VARCHAR(60)    NOT NULL,
    refund_amount       DECIMAL(12,2)  NOT NULL,
    is_resalable        TINYINT(1)     NOT NULL DEFAULT 0,
    return_status       VARCHAR(30)    NOT NULL,
    is_synthetic        TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_returns PRIMARY KEY (return_id),
    CONSTRAINT fk_returns_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT fk_returns_order_item FOREIGN KEY (order_item_id) REFERENCES order_items (order_item_id),
    CONSTRAINT fk_returns_product FOREIGN KEY (product_id) REFERENCES products (product_id),
    CONSTRAINT chk_returns_status CHECK (
        return_status IN ('Refunded', 'Approved', 'Rejected', 'Goodwill Refund No Return')
    ),
    CONSTRAINT chk_returns_qty_amt CHECK (returned_quantity > 0 AND refund_amount >= 0),
    CONSTRAINT chk_returns_dates CHECK (refund_date IS NULL OR refund_date >= return_request_date),
    CONSTRAINT chk_returns_flags CHECK (is_resalable IN (0, 1) AND is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_returns_order ON returns (order_id);
CREATE INDEX idx_returns_product_date ON returns (product_id, return_request_date);
CREATE INDEX idx_returns_reason ON returns (return_reason);

-- ----------------------------------------------------------------------------
-- 10. payment_transactions (Fact) — Grain: 1 row per payment/refund event
-- ----------------------------------------------------------------------------
CREATE TABLE payment_transactions (
    transaction_id     VARCHAR(20)    NOT NULL,
    order_id           VARCHAR(16)    NOT NULL,
    transaction_date   DATETIME       NOT NULL,
    transaction_type   VARCHAR(20)    NOT NULL,
    payment_method     VARCHAR(20)    NOT NULL,
    payment_gateway    VARCHAR(30)    NOT NULL,
    amount             DECIMAL(12,2)  NOT NULL,
    gateway_fee        DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    transaction_status VARCHAR(20)    NOT NULL,
    settlement_date    DATE           NULL,
    is_synthetic       TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_payment_transactions PRIMARY KEY (transaction_id),
    CONSTRAINT fk_pay_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT chk_pay_type CHECK (
        transaction_type IN ('Charge', 'COD Collection', 'Refund', 'Failed Attempt')
    ),
    CONSTRAINT chk_pay_method CHECK (
        payment_method IN ('UPI', 'Card', 'Wallet', 'NetBanking', 'COD')
    ),
    CONSTRAINT chk_pay_gateway CHECK (
        payment_gateway IN ('Razorpay', 'Cashfree', 'COD-3PL', 'Marketplace Settlement', 'QComm B2B')
    ),
    CONSTRAINT chk_pay_status CHECK (transaction_status IN ('Success', 'Failed', 'Pending')),
    CONSTRAINT chk_pay_amounts CHECK (amount >= 0 AND gateway_fee >= 0),
    CONSTRAINT chk_pay_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_pay_order ON payment_transactions (order_id);
CREATE INDEX idx_pay_date_status ON payment_transactions (transaction_date, transaction_type, transaction_status);

-- ----------------------------------------------------------------------------
-- 11. inventory (Fact) — Grain: 1 row per (snapshot_month, product_id, warehouse)
-- ----------------------------------------------------------------------------
CREATE TABLE inventory (
    inventory_id             VARCHAR(20)    NOT NULL,
    snapshot_month           DATE           NOT NULL,
    product_id               VARCHAR(12)    NOT NULL,
    warehouse                VARCHAR(30)    NOT NULL,
    opening_stock            INT            NOT NULL,
    units_received           INT            NOT NULL,
    units_sold               INT            NOT NULL,
    units_returned_resalable INT            NOT NULL DEFAULT 0,
    units_damaged_expired    INT            NOT NULL DEFAULT 0,
    closing_stock            INT            NOT NULL,
    stockout_days            INT            NOT NULL DEFAULT 0,
    inventory_value_cost     DECIMAL(14,2)  NOT NULL,
    is_synthetic             TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_inventory PRIMARY KEY (inventory_id),
    CONSTRAINT uq_inv_month_prod_wh UNIQUE (snapshot_month, product_id, warehouse),
    CONSTRAINT fk_inv_product FOREIGN KEY (product_id) REFERENCES products (product_id),
    CONSTRAINT chk_inv_wh CHECK (warehouse IN ('Mumbai Central', 'Delhi Hub', 'QComm Pool')),
    CONSTRAINT chk_inv_counts CHECK (
        opening_stock >= 0 AND units_received >= 0 AND units_sold >= 0
        AND units_returned_resalable >= 0 AND units_damaged_expired >= 0
        AND closing_stock >= 0 AND stockout_days BETWEEN 0 AND 31
        AND inventory_value_cost >= 0
    ),
    CONSTRAINT chk_inv_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_inv_product_month ON inventory (product_id, snapshot_month);

-- ----------------------------------------------------------------------------
-- 12. operating_costs (Fact) — Grain: 1 row per (cost_month, category, subcategory)
-- ----------------------------------------------------------------------------
CREATE TABLE operating_costs (
    cost_id          VARCHAR(16)    NOT NULL,
    cost_month       DATE           NOT NULL,
    cost_category    VARCHAR(40)    NOT NULL,
    cost_subcategory VARCHAR(60)    NOT NULL,
    cost_type        VARCHAR(15)    NOT NULL DEFAULT 'Fixed',
    amount           DECIMAL(14,2)  NOT NULL,
    notes            VARCHAR(200)   NULL,
    is_synthetic     TINYINT(1)     NOT NULL DEFAULT 1,
    CONSTRAINT pk_operating_costs PRIMARY KEY (cost_id),
    CONSTRAINT uq_opex_month_cat_sub UNIQUE (cost_month, cost_category, cost_subcategory),
    CONSTRAINT chk_opex_cat CHECK (
        cost_category IN (
            'Salaries', 'Rent & Warehousing', 'Software & SaaS',
            'Agency & Creative Retainers', 'Legal, Audit & Compliance', 'Other Overhead'
        )
    ),
    CONSTRAINT chk_opex_type CHECK (cost_type = 'Fixed'),
    CONSTRAINT chk_opex_amount CHECK (amount >= 0),
    CONSTRAINT chk_opex_synthetic CHECK (is_synthetic = 1)
) ENGINE=InnoDB;

CREATE INDEX idx_opex_month ON operating_costs (cost_month, cost_category);
