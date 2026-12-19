-- ============================================================================
-- Velora Beauty — Cross-Tool Reconciliation Checks (Module 5)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS.
-- Compares SQL view outputs against Excel (Checks tab) & Module 3 validation totals.
-- Tolerance: <= ₹1.00 (handles rounding precision across tools).
-- ============================================================================

USE velora_bi;

WITH sql_totals AS (
    SELECT
        SUM(placed_orders) AS placed_orders,
        SUM(gmv) AS gmv,
        SUM(gross_revenue) AS gross_rev,
        SUM(realised_net_rev) AS net_rev,
        SUM(net_cogs) AS net_cogs,
        SUM(cm2) AS cm2,
        SUM(marketing_spend) AS mkt_spend,
        SUM(cm3) AS cm3,
        SUM(fixed_costs) AS fixed_costs,
        SUM(operating_profit) AS op_profit
    FROM v_monthly_pnl
),
sku_tot AS (
    SELECT SUM(cm3) AS sku_cm3 FROM v_sku_profitability
),
city_tot AS (
    SELECT SUM(cm3) AS city_cm3 FROM v_city_performance
),
cust_tot AS (
    SELECT COUNT(*) AS total_customers FROM v_customer_ltv
)
SELECT 'Placed Orders' AS check_name, s.placed_orders AS sql_val, 76188.00 AS excel_ref, s.placed_orders - 76188.00 AS diff,
       CASE WHEN ABS(s.placed_orders - 76188.00) = 0 THEN 'PASS' ELSE 'FAIL' END AS status FROM sql_totals s
UNION ALL SELECT 'GMV', ROUND(s.gmv, 2), 110971949.00, ROUND(s.gmv - 110971949.00, 2),
       CASE WHEN ABS(s.gmv - 110971949.00) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'Realised Net Revenue', ROUND(s.net_rev, 2), 69990399.81, ROUND(s.net_rev - 69990399.81, 2),
       CASE WHEN ABS(s.net_rev - 69990399.81) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'Pre-Mktg CM2', ROUND(s.cm2, 2), 29860084.57, ROUND(s.cm2 - 29860084.57, 2),
       CASE WHEN ABS(s.cm2 - 29860084.57) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'Marketing Spend', ROUND(s.mkt_spend, 2), 16209876.24, ROUND(s.mkt_spend - 16209876.24, 2),
       CASE WHEN ABS(s.mkt_spend - 16209876.24) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'CM3 (Monthly PnL)', ROUND(s.cm3, 2), 13650208.33, ROUND(s.cm3 - 13650208.33, 2),
       CASE WHEN ABS(s.cm3 - 13650208.33) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'CM3 (SKU View)', ROUND(k.sku_cm3, 2), 13650208.33, ROUND(k.sku_cm3 - 13650208.33, 2),
       CASE WHEN ABS(k.sku_cm3 - 13650208.33) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sku_tot k
UNION ALL SELECT 'CM3 (City View)', ROUND(c.city_cm3, 2), 13650208.33, ROUND(c.city_cm3 - 13650208.33, 2),
       CASE WHEN ABS(c.city_cm3 - 13650208.33) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM city_tot c
UNION ALL SELECT 'Fixed Costs', ROUND(s.fixed_costs, 2), 13753777.43, ROUND(s.fixed_costs - 13753777.43, 2),
       CASE WHEN ABS(s.fixed_costs - 13753777.43) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'Operating Profit', ROUND(s.op_profit, 2), -103569.10, ROUND(s.op_profit - (-103569.10), 2),
       CASE WHEN ABS(s.op_profit - (-103569.10)) <= 1.00 THEN 'PASS' ELSE 'FAIL' END FROM sql_totals s
UNION ALL SELECT 'Total Customers', ct.total_customers, 40000, ct.total_customers - 40000,
       CASE WHEN ct.total_customers = 40000 THEN 'PASS' ELSE 'FAIL' END FROM cust_tot ct;
