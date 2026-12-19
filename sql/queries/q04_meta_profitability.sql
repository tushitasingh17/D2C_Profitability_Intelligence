-- ============================================================================
-- Q04: Is Meta advertising profitable after discounts, returns and fulfilment costs?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Read v_channel_performance comparing Platform ROAS vs DB ROAS vs O1 POAS vs Cohort POAS.
-- CRITICAL CAVEAT: Attribution != Incrementality (observational data cannot prove causal lift).
-- Expected Output: 5 rows (all channels side by side for context).
-- ============================================================================
USE velora_bi;

SELECT
    channel,
    new_customers,
    ROUND(spend / 100000, 2) AS spend_lakhs,
    ROUND(cac, 2) AS paid_cac,
    ROUND(platform_roas, 2) AS plat_roas_x,
    ROUND(db_attr_roas, 2) AS db_attr_roas_x,
    ROUND(order1_poas, 2) AS o1_poas_x,
    ROUND(cohort_poas, 2) AS cohort_poas_x,
    ROUND(order1_cm3 / 100000, 2) AS o1_cm3_lakhs,
    ROUND(100.0 * mature_repeat_rate, 1) AS repeat_pct
FROM v_channel_performance
ORDER BY spend DESC;
-- Interpretation: Meta looks great on Platform ROAS (3.91x), yet loses ₹30.4L on Order-1 CM3 (0.68x POAS) and clears only 1.10x POAS across full cohorts.
-- Because Meta over-attributes by ~34% and captures non-incremental buyers, true incremental Meta profit is likely BELOW breakeven — run a geo-holdout test before scaling!
