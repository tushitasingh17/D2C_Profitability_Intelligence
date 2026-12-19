-- ============================================================================
-- Q08: Are discount-led customers less profitable than full-price customers?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Bucket mature >=180d customers by their FIRST order's discount % (order_items snapshot)
--           and compare repeat rate, O1 return rate, lifetime CM2, and Net CLV.
-- CAVEAT: Observational association (heavy-discount buyers self-select via Affiliates/festive sales!).
-- ============================================================================
USE velora_bi;

WITH o1 AS (
    SELECT
        ca.customer_id,
        op.discount_amount / NULLIF(op.gmv, 0) AS o1_disc_pct,
        op.cm2 AS o1_cm2,
        op.has_physical_return AS o1_ret,
        CASE WHEN op.delivery_status = 'Delivered' THEN 1 ELSE 0 END AS o1_del,
        clv.lifetime_cm2,
        clv.historical_net_clv,
        clv.is_repeat_180d,
        clv.is_mature_180d
    FROM customer_acquisition ca
    JOIN v_order_profitability op ON ca.first_order_id = op.order_id
    JOIN v_customer_ltv clv ON ca.customer_id = clv.customer_id
    WHERE ca.acquisition_date <= '2026-05-31'
)
SELECT
    CASE
        WHEN o1_disc_pct < 0.001 THEN '1. Full Price (0%)'
        WHEN o1_disc_pct <= 0.15 THEN '2. Light (1-15%)'
        WHEN o1_disc_pct < 0.25 THEN '3. Medium (16-24%)'
        ELSE '4. Heavy (25%+)'
    END AS first_order_disc_band,
    COUNT(*) AS customers,
    ROUND(100.0 * AVG(o1_disc_pct), 1) AS avg_disc_pct,
    ROUND(100.0 * SUM(o1_ret) / NULLIF(SUM(o1_del), 0), 1) AS o1_return_pct,
    ROUND(100.0 * SUM(is_repeat_180d) / NULLIF(SUM(is_mature_180d), 0), 1) AS repeat_rate_pct,
    ROUND(AVG(lifetime_cm2), 0) AS avg_lifetime_cm2,
    ROUND(AVG(historical_net_clv), 0) AS avg_net_clv
FROM o1
GROUP BY first_order_disc_band
ORDER BY first_order_disc_band;
-- Interpretation: Heavy-discount (25%+) first-order buyers repeat at ~26% (₹191 Net CLV) vs ~60% (₹1,006 Net CLV) for Full-Price buyers!
-- Light 1–15% offers match full-price CLV closely — cap blanket promos instead of discounting indiscriminately.
