-- ============================================================================
-- Q02: Which ~20% of SKUs generate most of the contribution profit?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Window running SUM ordered by CM3 DESC to compute Pareto cumulative share.
-- Expected Output: 36 SKUs ranked by CM3 with cumulative % and Pareto bucket.
-- ============================================================================
USE velora_bi;

WITH ranked AS (
    SELECT
        product_id,
        product_name,
        category,
        units_sold,
        ROUND(realised_net_rev, 0) AS net_rev,
        ROUND(cm3, 0) AS cm3,
        ROUND(100.0 * cm3_margin_pct, 1) AS cm3_pct,
        ROW_NUMBER() OVER (ORDER BY cm3 DESC) AS sku_rank,
        SUM(cm3) OVER (ORDER BY cm3 DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cum_cm3,
        SUM(cm3) OVER () AS total_cm3
    FROM v_sku_profitability
)
SELECT
    sku_rank,
    product_id,
    product_name,
    category,
    units_sold,
    net_rev,
    cm3,
    cm3_pct,
    ROUND(100.0 * cum_cm3 / NULLIF(total_cm3, 0), 1) AS cum_cm3_pct,
    CASE WHEN sku_rank <= 8 THEN 'Top ~22% (Core Profit Engine)'
         WHEN cm3 < 0 THEN 'Negative CM3 Bleeder'
         ELSE 'Mid / Tail' END AS pareto_group
FROM ranked
ORDER BY sku_rank;
-- Interpretation: Top 8 of 36 SKUs (22.2%) generate 65.7% of total SKU CM3, led by Vitamin C, BarrierFix, PeptideLift, AquaShield, and Niacinamide.
-- Meanwhile 4 high-volume promo/low-ticket/heavy SKUs lose >₹7.4L combined CM3 despite selling ~28k units!
