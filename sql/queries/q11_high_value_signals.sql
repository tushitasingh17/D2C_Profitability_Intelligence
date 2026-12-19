-- ============================================================================
-- Q11: Which customers are likely to become high-value? (Early 30-Day Signals)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Preview leakage-safe Day-0..30 features vs NEXT-180-day (Day 31..210) CM2
--           for mature customers (acquired <= 2026-04-30 so full Day 210 window exists!).
--           (Full ML modelling + baselines built in Module 7.)
-- ============================================================================
USE velora_bi;

WITH elig AS (
    SELECT customer_id, acquisition_date, acquisition_channel, first_order_id
    FROM customer_acquisition
    WHERE acquisition_date <= '2026-04-30'
),
o1_feat AS (
    SELECT
        e.customer_id,
        e.acquisition_channel,
        op.payment_group,
        op.shipping_city_tier,
        CASE WHEN op.discount_amount / NULLIF(op.gmv, 0) >= 0.25 THEN 'Heavy Disc (25%+)' ELSE 'Low/Mod Disc (<25%)' END AS o1_disc_grp,
        CASE WHEN op.order_status IN ('Returned', 'RTO') THEN 1 ELSE 0 END AS o1_bad_exp,
        MAX(CASE WHEN p.category = 'Serums' THEN 1 ELSE 0 END) AS o1_has_serum
    FROM elig e
    JOIN v_order_profitability op ON e.first_order_id = op.order_id
    JOIN order_items oi ON op.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY e.customer_id, e.acquisition_channel, op.payment_group, op.shipping_city_tier, o1_disc_grp, o1_bad_exp
),
early_repeat AS (
    SELECT e.customer_id, COUNT(DISTINCT op.order_id) AS orders_d0_30
    FROM elig e
    JOIN v_order_profitability op ON e.customer_id = op.customer_id
    WHERE DATEDIFF(op.order_date, e.acquisition_date) BETWEEN 0 AND 30
    GROUP BY e.customer_id
),
fut_180 AS (
    SELECT e.customer_id, SUM(op.cm2) AS future_cm2_d31_210
    FROM elig e
    JOIN v_order_profitability op ON e.customer_id = op.customer_id
    WHERE DATEDIFF(op.order_date, e.acquisition_date) BETWEEN 31 AND 210
    GROUP BY e.customer_id
)
SELECT
    f.payment_group,
    f.o1_disc_grp,
    CASE WHEN COALESCE(er.orders_d0_30, 1) >= 2 THEN 'Ordered 2+ in D30' ELSE '1 Order in D30' END AS early_2nd_ord,
    COUNT(*) AS customers,
    ROUND(AVG(COALESCE(fu.future_cm2_d31_210, 0)), 0) AS avg_future_cm2_d31_210,
    ROUND(100.0 * SUM(CASE WHEN f.o1_has_serum = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS serum_share_pct
FROM o1_feat f
LEFT JOIN early_repeat er ON f.customer_id = er.customer_id
LEFT JOIN fut_180 fu ON f.customer_id = fu.customer_id
GROUP BY f.payment_group, f.o1_disc_grp, early_2nd_ord
ORDER BY avg_future_cm2_d31_210 DESC;
-- Interpretation: Customers who are Prepaid, take <25% discount on Order 1, buy a Serum, and reorder within 30 days deliver vastly higher Day 31–210 CM2!
-- Notice strict leakage guard: features stop at Day 30, target starts at Day 31 — Module 7 tests whether ML beats simple rule heuristics.
