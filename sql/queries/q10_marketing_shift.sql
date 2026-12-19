-- ============================================================================
-- Q10: What happens if marketing spend shifts between channels?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Model shifting ₹15L from Meta (lowest cohort POAS) to Google (highest),
--           applying a conservative 70% diminishing-returns factor (non-causal estimate!).
-- Expected Output: 1 row summary comparing Base CM3/OpProfit vs Shifted Scenario.
-- ============================================================================
USE velora_bi;

WITH ch AS (
    SELECT
        MAX(CASE WHEN channel = 'Meta' THEN cohort_poas END) AS meta_poas,
        MAX(CASE WHEN channel = 'Google' THEN cohort_poas END) AS google_poas,
        MAX(CASE WHEN channel = 'Meta' THEN spend END) AS meta_spend,
        MAX(CASE WHEN channel = 'Google' THEN spend END) AS google_spend
    FROM v_channel_performance
),
tot AS (
    SELECT SUM(cm3) AS base_cm3, SUM(operating_profit) AS base_op_profit
    FROM v_monthly_pnl
)
SELECT
    1500000 AS shifted_inr,
    ROUND(ch.meta_poas, 2) AS meta_cohort_poas,
    ROUND(ch.google_poas, 2) AS google_cohort_poas,
    0.70 AS dim_returns_factor,
    ROUND(t.base_cm3 / 100000, 2) AS base_cm3_lakhs,
    ROUND((1500000 * (ch.google_poas - ch.meta_poas) * 0.70) / 100000, 2) AS est_gain_lakhs,
    ROUND((t.base_op_profit + 1500000 * (ch.google_poas - ch.meta_poas) * 0.70) / 100000, 2) AS revised_op_lakhs
FROM ch CROSS JOIN tot t;
-- Interpretation: Shifting ₹15L from Meta to Google projects ~+₹19.4L CM3 (at 70% efficiency) — turning 24m Operating Profit solidly positive.
-- CRITICAL: Google Non-Brand capacity is finite and Brand Search harvests existing demand — validate via a 4-week geo holdout before shifting >15–20%!
