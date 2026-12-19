-- ============================================================================
-- Q12: Which products to promote, improve, reprice, or discontinue?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Combine CM3, CM3 %, units sold, return/defect count, stockout days & expired write-offs
--           from v_sku_profitability into an actionable SKU decision matrix.
-- ============================================================================
USE velora_bi;

SELECT
    product_id,
    product_name,
    category,
    units_sold,
    ROUND(100.0 * avg_discount_pct, 1) AS avg_disc_pct,
    ROUND(cm3 / 100000, 2) AS cm3_lakhs,
    ROUND(100.0 * cm3_margin_pct, 1) AS cm3_pct,
    ROUND(100.0 * sku_return_rate, 1) AS ret_pct,
    pump_defect_units,
    ROUND(100.0 * pump_defect_units / NULLIF(delivered_units, 0), 2) AS pump_defect_pct,
    stockout_days,
    expired_units,
    CASE
        WHEN cm3 < 0 THEN 'REPRICE / CAP PROMO'
        WHEN 1.0 * pump_defect_units / NULLIF(delivered_units, 0) >= 0.012 THEN 'IMPROVE (FIX DEFECT)'
        WHEN units_sold < 1000 AND expired_units >= 100 THEN 'DISCONTINUE'
        WHEN stockout_days >= 10 AND cm3 >= 800000 THEN 'PROMOTE + FIX STOCKOUT'
        WHEN cm3 >= 700000 AND cm3_margin_pct >= 0.20 THEN 'PROMOTE / SCALE'
        ELSE 'MAINTAIN'
    END AS strategic_action
FROM v_sku_profitability
ORDER BY strategic_action, cm3 DESC;
-- Interpretation: Separates fixable operational issues (SKU006 pump defect -> Improve; SKU010 May stockouts -> Fix Stockout)
-- from pricing bleeders (SKU012/015/026/027 -> Reprice/Bundle/Cap Promo) and dead-weight expired SKUs (SKU022/035/036 -> Discontinue).
