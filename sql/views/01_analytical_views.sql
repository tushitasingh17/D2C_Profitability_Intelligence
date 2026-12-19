-- ============================================================================
-- Velora Beauty — Analytical Views (MySQL 8.0+, Module 5)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS.
-- Every view strictly mirrors docs/02_kpi_definitions.md (Single Source of Truth)
-- and pre-aggregates child tables before joining to eliminate fan-out.
-- ============================================================================

USE velora_bi;

-- ----------------------------------------------------------------------------
-- 1. v_order_profitability
-- GRAIN: 1 row per placed order (Completed, Returned, RTO)
-- PURPOSE: Order-level P&L bridge incl. D-006 pro-rata marketing allocation
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_order_profitability AS
WITH oi_agg AS (
    SELECT
        oi.order_id,
        SUM(oi.quantity) AS units,
        SUM(oi.quantity * oi.unit_list_price) AS gmv,
        SUM(oi.discount_amount) AS discount_amount,
        SUM(oi.gross_line_amount) AS gross_revenue,
        SUM(oi.gst_amount) AS gst_amount,
        SUM(oi.net_line_amount) AS placed_net_rev,
        SUM(oi.quantity * oi.unit_cost) AS gross_cogs,
        SUM(oi.quantity * oi.unit_cost * p.rto_resalable_pct) AS rto_recoverable_cogs
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY oi.order_id
),
pg_agg AS (
    SELECT order_id, SUM(gateway_fee) AS gateway_fee
    FROM payment_transactions
    GROUP BY order_id
),
ret_agg AS (
    SELECT
        r.order_id,
        SUM(r.refund_amount) AS refund_incl_gst,
        SUM(r.refund_amount / (1 + p.gst_rate)) AS refund_ex_gst,
        SUM(CASE WHEN r.is_resalable = 1 THEN r.returned_quantity * p.unit_cost ELSE 0 END) AS resalable_ret_cogs,
        MAX(CASE WHEN r.return_status = 'Refunded' THEN 1 ELSE 0 END) AS has_physical_return
    FROM returns r
    JOIN products p ON r.product_id = p.product_id
    GROUP BY r.order_id
),
ms_pool AS (
    SELECT
        DATE_FORMAT(ms.spend_date, '%Y-%m') AS ym,
        CASE WHEN mc.sales_channel_target = 'All' THEN 'Website' ELSE mc.sales_channel_target END AS sales_channel,
        SUM(ms.spend) AS pool_spend
    FROM marketing_spend ms
    JOIN marketing_campaigns mc ON ms.campaign_id = mc.campaign_id
    GROUP BY ym, sales_channel
),
base AS (
    SELECT
        o.order_id,
        o.customer_id,
        o.order_date,
        DATE_FORMAT(o.order_date, '%Y-%m') AS ym,
        CASE WHEN o.order_date < '2025-12-01' THEN 'Year 1' ELSE 'Year 2' END AS business_year,
        o.sales_channel,
        o.campaign_id,
        o.payment_method,
        CASE WHEN o.payment_method = 'COD' THEN 'COD' ELSE 'Prepaid' END AS payment_group,
        o.order_status,
        o.discount_type,
        o.shipping_city,
        o.shipping_state,
        o.shipping_city_tier,
        d.courier_partner,
        d.shipping_zone,
        d.delivery_status,
        d.is_late,
        oi.units,
        oi.gmv,
        oi.discount_amount,
        oi.gross_revenue,
        oi.gst_amount,
        oi.placed_net_rev,
        COALESCE(r.refund_incl_gst, 0) AS refund_incl_gst,
        COALESCE(r.refund_ex_gst, 0) AS ret_rev_ex_gst,
        CASE WHEN d.delivery_status = 'RTO' THEN oi.placed_net_rev ELSE 0 END AS rto_rev_ex_gst,
        (oi.placed_net_rev - COALESCE(r.refund_ex_gst, 0)
            - CASE WHEN d.delivery_status = 'RTO' THEN oi.placed_net_rev ELSE 0 END) AS realised_net_rev,
        (oi.gross_cogs
            - CASE WHEN d.delivery_status = 'RTO' THEN oi.rto_recoverable_cogs ELSE 0 END
            - COALESCE(r.resalable_ret_cogs, 0)) AS net_cogs,
        o.channel_fee,
        d.shipping_cost,
        d.reverse_shipping_cost,
        o.packaging_cost,
        COALESCE(pg.gateway_fee, 0) AS gateway_fee,
        COALESCE(r.has_physical_return, 0) AS has_physical_return,
        COALESCE(mp.pool_spend, 0) * (
            oi.gross_revenue / NULLIF(SUM(oi.gross_revenue) OVER (
                PARTITION BY DATE_FORMAT(o.order_date, '%Y-%m'), o.sales_channel
            ), 0)
        ) AS allocated_marketing
    FROM orders o
    JOIN oi_agg oi ON o.order_id = oi.order_id
    JOIN deliveries d ON o.order_id = d.order_id
    LEFT JOIN pg_agg pg ON o.order_id = pg.order_id
    LEFT JOIN ret_agg r ON o.order_id = r.order_id
    LEFT JOIN ms_pool mp ON DATE_FORMAT(o.order_date, '%Y-%m') = mp.ym AND o.sales_channel = mp.sales_channel
    WHERE o.order_status IN ('Completed', 'Returned', 'RTO')
)
SELECT
    *,
    (realised_net_rev - net_cogs) AS gross_profit,
    (realised_net_rev - net_cogs - channel_fee - shipping_cost - reverse_shipping_cost - packaging_cost - gateway_fee) AS cm2,
    (realised_net_rev - net_cogs - channel_fee - shipping_cost - reverse_shipping_cost - packaging_cost - gateway_fee - allocated_marketing) AS cm3
FROM base;


-- ----------------------------------------------------------------------------
-- 2. v_sku_profitability
-- GRAIN: 1 row per SKU (36 rows)
-- PURPOSE: Full CM3 SKU P&L (reconciles 100% to v_order_profitability, incl. goodwill refunds)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_sku_profitability AS
WITH ret_line AS (
    SELECT
        r.order_item_id,
        SUM(r.returned_quantity) AS ret_qty,
        SUM(r.refund_amount / (1 + p.gst_rate)) AS ret_rev_ex_gst,
        SUM(CASE WHEN r.is_resalable = 1 THEN r.returned_quantity * p.unit_cost ELSE 0 END) AS resal_cogs
    FROM returns r
    JOIN products p ON r.product_id = p.product_id
    WHERE r.order_item_id IS NOT NULL
    GROUP BY r.order_item_id
),
gw_prod AS (
    SELECT
        r.product_id,
        SUM(r.refund_amount / (1 + p.gst_rate)) AS gw_rev_ex_gst,
        SUM(CASE WHEN r.is_resalable = 1 THEN r.returned_quantity * p.unit_cost ELSE 0 END) AS gw_resal_cogs
    FROM returns r
    JOIN products p ON r.product_id = p.product_id
    WHERE r.order_item_id IS NULL
    GROUP BY r.product_id
),
line_pnl AS (
    SELECT
        oi.product_id,
        oi.quantity,
        CASE WHEN op.delivery_status = 'Delivered' THEN oi.quantity ELSE 0 END AS delivered_qty,
        COALESCE(rl.ret_qty, 0) AS ret_qty,
        oi.quantity * oi.unit_list_price AS line_gmv,
        oi.discount_amount AS line_disc,
        oi.gross_line_amount AS line_gross,
        (oi.net_line_amount - COALESCE(rl.ret_rev_ex_gst, 0)
            - CASE WHEN op.delivery_status = 'RTO' THEN oi.net_line_amount ELSE 0 END) AS line_net_rev,
        (oi.quantity * oi.unit_cost
            - CASE WHEN op.delivery_status = 'RTO' THEN oi.quantity * oi.unit_cost * p.rto_resalable_pct ELSE 0 END
            - COALESCE(rl.resal_cogs, 0)) AS line_net_cogs,
        (oi.gross_line_amount / NULLIF(op.gross_revenue, 0))
            * (op.channel_fee + op.shipping_cost + op.reverse_shipping_cost + op.packaging_cost + op.gateway_fee) AS line_fulfil_fees,
        (oi.gross_line_amount / NULLIF(op.gross_revenue, 0)) * op.allocated_marketing AS line_mkt
    FROM order_items oi
    JOIN v_order_profitability op ON oi.order_id = op.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN ret_line rl ON oi.order_item_id = rl.order_item_id
),
inv_agg AS (
    SELECT
        product_id,
        SUM(stockout_days) AS stockout_days,
        SUM(units_damaged_expired) AS expired_units
    FROM inventory
    GROUP BY product_id
),
pump_agg AS (
    SELECT product_id, SUM(returned_quantity) AS pump_defect_units
    FROM returns
    WHERE return_reason = 'Pump / Packaging Defect'
    GROUP BY product_id
)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.list_price AS current_mrp,
    p.unit_cost AS current_unit_cost,
    SUM(lp.quantity) AS units_sold,
    SUM(lp.delivered_qty) AS delivered_units,
    SUM(lp.ret_qty) AS returned_units,
    SUM(lp.ret_qty) / NULLIF(SUM(lp.delivered_qty), 0) AS sku_return_rate,
    SUM(lp.line_gmv) AS gmv,
    SUM(lp.line_disc) AS discount_amount,
    SUM(lp.line_disc) / NULLIF(SUM(lp.line_gmv), 0) AS avg_discount_pct,
    SUM(lp.line_gross) AS gross_revenue,
    SUM(lp.line_net_rev) - COALESCE(gw.gw_rev_ex_gst, 0) AS realised_net_rev,
    SUM(lp.line_net_cogs) - COALESCE(gw.gw_resal_cogs, 0) AS net_cogs,
    (SUM(lp.line_net_rev) - COALESCE(gw.gw_rev_ex_gst, 0)) - (SUM(lp.line_net_cogs) - COALESCE(gw.gw_resal_cogs, 0)) AS gross_profit,
    SUM(lp.line_fulfil_fees) AS fees_and_fulfilment,
    SUM(lp.line_mkt) AS allocated_marketing,
    (SUM(lp.line_net_rev) - COALESCE(gw.gw_rev_ex_gst, 0))
        - (SUM(lp.line_net_cogs) - COALESCE(gw.gw_resal_cogs, 0))
        - SUM(lp.line_fulfil_fees) - SUM(lp.line_mkt) AS cm3,
    ((SUM(lp.line_net_rev) - COALESCE(gw.gw_rev_ex_gst, 0))
        - (SUM(lp.line_net_cogs) - COALESCE(gw.gw_resal_cogs, 0))
        - SUM(lp.line_fulfil_fees) - SUM(lp.line_mkt))
        / NULLIF(SUM(lp.line_net_rev) - COALESCE(gw.gw_rev_ex_gst, 0), 0) AS cm3_margin_pct,
    COALESCE(ia.stockout_days, 0) AS stockout_days,
    COALESCE(ia.expired_units, 0) AS expired_units,
    COALESCE(pa.pump_defect_units, 0) AS pump_defect_units
FROM products p
JOIN line_pnl lp ON p.product_id = lp.product_id
LEFT JOIN gw_prod gw ON p.product_id = gw.product_id
LEFT JOIN inv_agg ia ON p.product_id = ia.product_id
LEFT JOIN pump_agg pa ON p.product_id = pa.product_id
GROUP BY p.product_id, p.product_name, p.category, p.list_price, p.unit_cost,
         gw.gw_rev_ex_gst, gw.gw_resal_cogs, ia.stockout_days, ia.expired_units, pa.pump_defect_units;


-- ----------------------------------------------------------------------------
-- 3. v_customer_ltv
-- GRAIN: 1 row per acquired customer (40,000 rows)
-- PURPOSE: Historical Realised Net CLV = SUM(CM2) - attributed_cac (D-007)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_customer_ltv AS
WITH cust_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS placed_orders,
        SUM(CASE WHEN order_status = 'Completed' THEN 1 ELSE 0 END) AS completed_orders,
        MAX(CASE WHEN order_status = 'Completed' THEN order_date END) AS last_completed_date,
        SUM(gross_revenue) AS lifetime_gross_rev,
        SUM(realised_net_rev) AS lifetime_net_rev,
        SUM(cm2) AS lifetime_cm2
    FROM v_order_profitability
    GROUP BY customer_id
)
SELECT
    ca.customer_id,
    ca.acquisition_date,
    DATE_FORMAT(ca.acquisition_date, '%Y-%m') AS cohort_month,
    ca.acquisition_channel,
    ca.acquisition_sales_channel,
    c.city,
    c.city_tier,
    c.is_email_opted_in,
    ca.attributed_cac,
    COALESCE(co.placed_orders, 0) AS placed_orders,
    COALESCE(co.completed_orders, 0) AS completed_orders,
    co.last_completed_date,
    COALESCE(co.lifetime_gross_rev, 0) AS lifetime_gross_rev,
    COALESCE(co.lifetime_net_rev, 0) AS lifetime_net_rev,
    COALESCE(co.lifetime_cm2, 0) AS lifetime_cm2,
    COALESCE(co.lifetime_cm2, 0) - ca.attributed_cac AS historical_net_clv,
    CASE WHEN ca.acquisition_date <= '2026-05-31' AND COALESCE(co.completed_orders, 0) >= 1 THEN 1 ELSE 0 END AS is_mature_180d,
    CASE WHEN ca.acquisition_date <= '2026-05-31' AND COALESCE(co.completed_orders, 0) >= 2 THEN 1 ELSE 0 END AS is_repeat_180d,
    CASE WHEN ca.acquisition_date <= '2026-09-01'
              AND (co.last_completed_date IS NULL OR co.last_completed_date < '2026-09-01')
         THEN 1 ELSE 0 END AS is_churned_90d
FROM customer_acquisition ca
JOIN customers c ON ca.customer_id = c.customer_id
LEFT JOIN cust_orders co ON ca.customer_id = co.customer_id;


-- ----------------------------------------------------------------------------
-- 4. v_channel_performance
-- GRAIN: 1 row per acquisition / marketing channel (5 rows)
-- PURPOSE: Compares Platform ROAS, DB Attr ROAS, Order-1 POAS & Cohort POAS
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_channel_performance AS
WITH spend_agg AS (
    SELECT
        channel,
        SUM(spend) AS total_spend,
        SUM(impressions) AS impressions,
        SUM(clicks) AS clicks,
        SUM(platform_reported_conversions) AS platform_conversions,
        SUM(platform_reported_revenue) AS platform_reported_rev
    FROM marketing_spend
    GROUP BY channel
),
db_attr AS (
    SELECT
        mc.channel,
        COUNT(*) AS db_attr_orders,
        SUM(op.gross_revenue) AS db_attr_gross_rev,
        SUM(op.cm2) AS db_attr_cm2
    FROM v_order_profitability op
    JOIN marketing_campaigns mc ON op.campaign_id = mc.campaign_id
    GROUP BY mc.channel
),
acq_agg AS (
    SELECT
        ca.acquisition_channel AS channel,
        COUNT(*) AS new_customers,
        SUM(op.cm2) AS order1_cm2,
        SUM(clv.lifetime_cm2) AS cohort_cm2,
        SUM(clv.is_mature_180d) AS mature_customers,
        SUM(clv.is_repeat_180d) AS mature_repeat_customers
    FROM customer_acquisition ca
    JOIN v_order_profitability op ON ca.first_order_id = op.order_id
    JOIN v_customer_ltv clv ON ca.customer_id = clv.customer_id
    GROUP BY ca.acquisition_channel
)
SELECT
    a.channel,
    a.new_customers,
    COALESCE(s.total_spend, 0) AS spend,
    COALESCE(s.total_spend, 0) / NULLIF(a.new_customers, 0) AS cac,
    COALESCE(s.platform_reported_rev, 0) / NULLIF(s.total_spend, 0) AS platform_roas,
    COALESCE(d.db_attr_gross_rev, 0) / NULLIF(s.total_spend, 0) AS db_attr_roas,
    a.order1_cm2 / NULLIF(s.total_spend, 0) AS order1_poas,
    a.cohort_cm2 / NULLIF(s.total_spend, 0) AS cohort_poas,
    a.order1_cm2 - COALESCE(s.total_spend, 0) AS order1_cm3,
    a.mature_repeat_customers / NULLIF(a.mature_customers, 0) AS mature_repeat_rate
FROM acq_agg a
LEFT JOIN spend_agg s ON a.channel = s.channel
LEFT JOIN db_attr d ON a.channel = d.channel;


-- ----------------------------------------------------------------------------
-- 5. v_city_performance
-- GRAIN: 1 row per standardised city (28 rows)
-- PURPOSE: Geography revenue vs CM3 %, COD share, RTO %, return %, freight/order
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_city_performance AS
SELECT
    shipping_city AS city,
    shipping_city_tier AS city_tier,
    COUNT(*) AS placed_orders,
    SUM(gmv) AS gmv,
    SUM(gross_revenue) AS gross_revenue,
    SUM(realised_net_rev) AS realised_net_rev,
    SUM(CASE WHEN payment_group = 'COD' THEN 1 ELSE 0 END) / COUNT(*) AS cod_share,
    SUM(CASE WHEN delivery_status = 'RTO' THEN 1 ELSE 0 END) / COUNT(*) AS rto_rate,
    SUM(has_physical_return) / NULLIF(SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END), 0) AS return_rate,
    SUM(shipping_cost + reverse_shipping_cost) / COUNT(*) AS shipping_per_order,
    SUM(cm2) AS cm2,
    SUM(allocated_marketing) AS allocated_marketing,
    SUM(cm3) AS cm3,
    SUM(cm3) / NULLIF(SUM(realised_net_rev), 0) AS cm3_margin_pct
FROM v_order_profitability
GROUP BY shipping_city, shipping_city_tier;


-- ----------------------------------------------------------------------------
-- 6. v_monthly_pnl
-- GRAIN: 1 row per calendar month (24 rows)
-- PURPOSE: Executive monthly P&L bridge incl. Fixed Costs, Op Profit & BEP
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_monthly_pnl AS
WITH m_ord AS (
    SELECT
        ym,
        business_year,
        COUNT(*) AS placed_orders,
        SUM(gmv) AS gmv,
        SUM(discount_amount) AS discount_amount,
        SUM(gross_revenue) AS gross_revenue,
        SUM(realised_net_rev) AS realised_net_rev,
        SUM(net_cogs) AS net_cogs,
        SUM(gross_profit) AS gross_profit,
        SUM(channel_fee) AS channel_fee,
        SUM(shipping_cost + reverse_shipping_cost) AS shipping_total,
        SUM(packaging_cost + gateway_fee) AS pkg_and_pg,
        SUM(cm2) AS cm2
    FROM v_order_profitability
    GROUP BY ym, business_year
),
m_mkt AS (
    SELECT DATE_FORMAT(spend_date, '%Y-%m') AS ym, SUM(spend) AS marketing_spend
    FROM marketing_spend
    GROUP BY ym
),
m_fix AS (
    SELECT DATE_FORMAT(cost_month, '%Y-%m') AS ym, SUM(amount) AS fixed_costs
    FROM operating_costs
    WHERE cost_type = 'Fixed'
    GROUP BY ym
)
SELECT
    o.ym,
    o.business_year,
    o.placed_orders,
    o.gross_revenue / NULLIF(o.placed_orders, 0) AS gross_aov,
    o.gmv,
    o.discount_amount,
    o.discount_amount / NULLIF(o.gmv, 0) AS avg_discount_pct,
    o.gross_revenue,
    o.realised_net_rev,
    o.net_cogs,
    o.gross_profit,
    o.gross_profit / NULLIF(o.realised_net_rev, 0) AS gross_margin_pct,
    o.channel_fee,
    o.shipping_total,
    o.pkg_and_pg,
    o.cm2,
    COALESCE(m.marketing_spend, 0) AS marketing_spend,
    o.cm2 - COALESCE(m.marketing_spend, 0) AS cm3,
    (o.cm2 - COALESCE(m.marketing_spend, 0)) / NULLIF(o.realised_net_rev, 0) AS cm3_margin_pct,
    COALESCE(f.fixed_costs, 0) AS fixed_costs,
    (o.cm2 - COALESCE(m.marketing_spend, 0)) - COALESCE(f.fixed_costs, 0) AS operating_profit
FROM m_ord o
LEFT JOIN m_mkt m ON o.ym = m.ym
LEFT JOIN m_fix f ON o.ym = f.ym
ORDER BY o.ym;
