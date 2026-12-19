-- ============================================================================
-- Velora Beauty — Intermediate SQL Queries (Module 5)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Covers: multi-table joins, SKU/category margin, RTO & return rates, CAC, SLA, settlements.
-- ============================================================================
USE velora_bi;

-- I1. Category-level Realised Net Revenue, Gross Margin & CM3
-- Business Question: Which skincare categories actually earn the most Contribution Profit?
-- Approach: Aggregate from v_sku_profitability (already reconciled to order grain — zero fan-out!).
-- Expected Output: 5 rows (category, units_sold, net_rev, gm_pct, cm3, cm3_pct)
SELECT
    category,
    SUM(units_sold) AS units_sold,
    ROUND(SUM(realised_net_rev), 2) AS net_rev,
    ROUND(100.0 * SUM(gross_profit) / NULLIF(SUM(realised_net_rev), 0), 1) AS gm_pct,
    ROUND(SUM(cm3), 2) AS cm3,
    ROUND(100.0 * SUM(cm3) / NULLIF(SUM(realised_net_rev), 0), 1) AS cm3_pct
FROM v_sku_profitability
GROUP BY category
ORDER BY cm3 DESC;
-- Interpretation: Serums generate outsized CM3 margin & profit rupees, whereas Cleansers/Sunscreens absorb heavier weight & promo drag.
-- Always compute category margin % as SUM(profit) / SUM(net_rev), never AVG(sku_margin_pct).

-- I2. RTO Rate by City Tier & Payment Mode (D-009 denominator: Dispatched)
-- Business Question: How sharply does RTO differ between COD and Prepaid across Indian city tiers?
-- Approach: Join orders + deliveries (1:0..1 safe) and apply conditional aggregation.
-- Expected Output: 6 rows (city_tier, payment_group, dispatched, rto_orders, rto_pct)
SELECT
    o.shipping_city_tier AS city_tier,
    CASE WHEN o.payment_method = 'COD' THEN 'COD' ELSE 'Prepaid' END AS payment_group,
    COUNT(*) AS dispatched,
    SUM(CASE WHEN d.delivery_status = 'RTO' THEN 1 ELSE 0 END) AS rto_orders,
    ROUND(100.0 * SUM(CASE WHEN d.delivery_status = 'RTO' THEN 1 ELSE 0 END) / COUNT(*), 1) AS rto_pct
FROM orders o
JOIN deliveries d ON o.order_id = d.order_id
GROUP BY o.shipping_city_tier, payment_group
ORDER BY city_tier, payment_group;
-- Interpretation: Tier-2 and Tier-3 COD orders suffer ~9–11x higher RTO than Prepaid, burning double courier freight with ₹0 revenue.
-- OTP confirmation, prepaid incentives, or selective COD caps should target Tier-2/3 COD first.

-- I3. Post-Delivery Return Rate by Return Reason (D-009 denominator: Delivered)
-- Business Question: What are the top reasons customers return delivered skincare products?
-- Approach: Filter physical returns (`return_status = 'Refunded'`) and compute % share + refund ₹.
-- Expected Output: ~7 rows sorted by returned_units descending
SELECT
    return_reason,
    COUNT(*) AS return_lines,
    SUM(returned_quantity) AS returned_units,
    ROUND(SUM(refund_amount), 2) AS refund_incl_gst,
    ROUND(100.0 * SUM(returned_quantity) / SUM(SUM(returned_quantity)) OVER (), 1) AS unit_share_pct
FROM returns
WHERE return_status = 'Refunded'
GROUP BY return_reason
ORDER BY returned_units DESC;
-- Interpretation: Skin reactions, texture/fragrance mismatch, and pump/packaging defects drive most opened (0% resalable) return losses.
-- Separating RTO from post-delivery returns prevents ops refusal issues from masking product-quality defects.

-- I4. Paid CAC by Acquisition Channel & Half-Year Trend
-- Business Question: How fast has Paid CAC drifted across acquisition channels over the 24 months?
-- Approach: Aggregate marketing_spend and customer_acquisition separately per (half_year, channel) to prevent fan-out.
-- Expected Output: 16 rows (half_year, channel, spend, new_cust, paid_cac)
WITH mkt AS (
    SELECT
        CONCAT(YEAR(spend_date), '-H', CASE WHEN MONTH(spend_date) <= 6 THEN 1 ELSE 2 END) AS half_year,
        channel,
        SUM(spend) AS spend
    FROM marketing_spend
    GROUP BY half_year, channel
),
acq AS (
    SELECT
        CONCAT(YEAR(acquisition_date), '-H', CASE WHEN MONTH(acquisition_date) <= 6 THEN 1 ELSE 2 END) AS half_year,
        acquisition_channel AS channel,
        COUNT(*) AS new_cust
    FROM customer_acquisition
    WHERE acquisition_channel <> 'Organic/Direct'
    GROUP BY half_year, channel
)
SELECT
    a.half_year,
    a.channel,
    ROUND(m.spend, 0) AS spend,
    a.new_cust,
    ROUND(m.spend / NULLIF(a.new_cust, 0), 2) AS paid_cac
FROM acq a
JOIN mkt m ON a.half_year = m.half_year AND a.channel = m.channel
ORDER BY a.channel, a.half_year;
-- Interpretation: Meta CAC inflated aggressively across the 24 months while Google stayed relatively stable.
-- Separate CTE aggregation avoids N x M join explosion between daily spend rows and customer acquisition rows.

-- I5. Late Delivery SLA % by Courier & Monsoon/Diwali Peak
-- Business Question: Which couriers miss SLAs most during Monsoon (Jul–Aug) and Diwali (Oct–Nov)?
-- Approach: Filter delivered rows in deliveries and compare peak vs normal months.
-- Expected Output: Courier x season rows showing delivered_orders and late_pct
SELECT
    courier_partner,
    CASE WHEN MONTH(dispatch_date) IN (7, 8, 10, 11) THEN 'Peak (Monsoon/Diwali)' ELSE 'Normal' END AS season,
    COUNT(*) AS delivered_orders,
    SUM(is_late) AS late_orders,
    ROUND(100.0 * SUM(is_late) / COUNT(*), 1) AS late_pct,
    ROUND(AVG(shipping_cost), 2) AS avg_fwd_shipping
FROM deliveries
WHERE delivery_status = 'Delivered' AND is_late IS NOT NULL
GROUP BY courier_partner, season
ORDER BY courier_partner, season;
-- Interpretation: Non-Q-Comm 3PL late-delivery rates jump roughly 3.5x during Monsoon and Diwali peak seasons.
-- Pre-positioning festive stock in Delhi Hub helps cut Zone-D transit time and late-delivery churn.
