-- ============================================================================
-- Q05: Which cohorts have the highest long-term value?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Group mature cohorts (<= 2025-11 for full 12m+ horizon, plus <= 2026-05 note) from v_customer_ltv.
-- Expected Output: 12+ rows (cohort_month, cohort_size, avg_cac, avg_cm2, avg_net_clv, ltv_cac_ratio, repeat_pct).
-- ============================================================================
USE velora_bi;

SELECT
    cohort_month,
    COUNT(*) AS cohort_size,
    ROUND(100.0 * SUM(CASE WHEN acquisition_channel = 'Meta' THEN 1 ELSE 0 END) / COUNT(*), 1) AS meta_share_pct,
    ROUND(AVG(attributed_cac), 2) AS avg_blended_cac,
    ROUND(AVG(lifetime_cm2), 2) AS avg_gross_clv_cm2,
    ROUND(AVG(historical_net_clv), 2) AS avg_net_clv,
    ROUND(AVG(lifetime_cm2) / NULLIF(AVG(attributed_cac), 0), 2) AS ltv_to_cac_x,
    ROUND(100.0 * SUM(is_repeat_180d) / NULLIF(SUM(is_mature_180d), 0), 1) AS repeat_pct
FROM v_customer_ltv
WHERE cohort_month <= '2026-05'
GROUP BY cohort_month
ORDER BY avg_net_clv DESC;
-- Interpretation: Earlier non-festive 2025 cohorts beat late-2025 Diwali/Meta-heavy cohorts by wide margins on Net CLV and LTV:CAC.
-- Younger cohorts also have fewer elapsed months — always compare cohorts at equal age (e.g., M6 or M12 maturity) in Python (Module 6)!
