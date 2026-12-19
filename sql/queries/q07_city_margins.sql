-- ============================================================================
-- Q07: Which cities have high revenue but poor contribution margin?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Filter Top-15 cities by Gross Revenue from v_city_performance and sort by CM3 %.
-- Expected Output: Top 15 cities sorted lowest-CM3 % first to expose margin drains.
-- ============================================================================
USE velora_bi;

WITH top_cities AS (
    SELECT *, ROW_NUMBER() OVER (ORDER BY gross_revenue DESC) AS rev_rank
    FROM v_city_performance
)
SELECT
    rev_rank,
    city,
    city_tier,
    placed_orders,
    ROUND(gross_revenue / 100000, 1) AS gross_rev_lakhs,
    ROUND(realised_net_rev / 100000, 1) AS net_rev_lakhs,
    ROUND(100.0 * cod_share, 1) AS cod_pct,
    ROUND(100.0 * rto_rate, 1) AS rto_pct,
    ROUND(shipping_per_order, 0) AS ship_per_ord,
    ROUND(cm3 / 100000, 2) AS cm3_lakhs,
    ROUND(100.0 * cm3_margin_pct, 1) AS cm3_pct
FROM top_cities
WHERE rev_rank <= 15
ORDER BY cm3_pct ASC;
-- Interpretation: Lucknow, Kanpur, Patna, and Jaipur rank Top-15 in revenue yet earn less than HALF the CM3 % of Mumbai/Bengaluru/Pune (~9–10.5% vs ~22–23%).
-- High COD shares (~55%), ~17% RTO, and Rest-of-India freight drive the drag — target OTP verification and prepaid nudges there first.
