-- ============================================================================
-- Q03: Which acquisition channel brings customers who repeat-purchase?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Filter to mature >=180-day cohorts (<= 2026-05-31) to avoid right-censoring bias.
-- Expected Output: 5 channels ordered by mature repeat rate descending.
-- ============================================================================
USE velora_bi;

SELECT
    acquisition_channel,
    COUNT(*) AS mature_customers,
    SUM(is_repeat_180d) AS repeat_customers,
    ROUND(100.0 * SUM(is_repeat_180d) / NULLIF(COUNT(*), 0), 1) AS repeat_rate_180d_pct,
    ROUND(AVG(attributed_cac), 2) AS avg_paid_cac,
    ROUND(AVG(lifetime_cm2), 2) AS avg_lifetime_cm2,
    ROUND(AVG(historical_net_clv), 2) AS avg_net_clv
FROM v_customer_ltv
WHERE is_mature_180d = 1
GROUP BY acquisition_channel
ORDER BY repeat_rate_180d_pct DESC;
-- Interpretation: Organic/Direct (63.8%) and Google (60.1%) bring the strongest repeat buyers; Affiliates (17.4%) bring one-and-done coupon hunters.
-- Note: Brand Search and Organic reflect existing brand equity, so repeat differences are observational rather than purely caused by the ad click.
