-- ============================================================================
-- Q01: Revenue is growing ~30% but contribution profit is declining. Why?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Compare Year 1 vs Year 2 across every margin % driver in v_monthly_pnl.
-- Expected Output: 2 rows (Year 1 vs Year 2) with YoY %, discount %, fee %, ship %, mkt %, CM3 %, OpProfit.
-- ============================================================================
USE velora_bi;

WITH y AS (
    SELECT
        business_year,
        SUM(placed_orders) AS orders,
        SUM(gmv) AS gmv,
        SUM(discount_amount) AS discount_amt,
        SUM(gross_revenue) AS gross_rev,
        SUM(realised_net_rev) AS net_rev,
        SUM(gross_profit) AS gp,
        SUM(channel_fee) AS ch_fee,
        SUM(shipping_total) AS ship_tot,
        SUM(pkg_and_pg) AS pkg_pg,
        SUM(marketing_spend) AS mkt_spend,
        SUM(cm3) AS cm3,
        SUM(fixed_costs) AS fixed_costs,
        SUM(operating_profit) AS op_profit
    FROM v_monthly_pnl
    GROUP BY business_year
)
SELECT
    business_year,
    orders,
    ROUND(gross_rev / 100000, 1) AS gross_rev_lakhs,
    ROUND(net_rev / 100000, 1) AS net_rev_lakhs,
    ROUND(100.0 * discount_amt / NULLIF(gmv, 0), 1) AS avg_disc_pct,
    ROUND(100.0 * gp / NULLIF(net_rev, 0), 1) AS gm_pct,
    ROUND(100.0 * ch_fee / NULLIF(net_rev, 0), 1) AS ch_fee_pct_net,
    ROUND(100.0 * ship_tot / NULLIF(net_rev, 0), 1) AS ship_pct_net,
    ROUND(100.0 * mkt_spend / NULLIF(net_rev, 0), 1) AS mkt_pct_net,
    ROUND(cm3 / 100000, 1) AS cm3_lakhs,
    ROUND(100.0 * cm3 / NULLIF(net_rev, 0), 1) AS cm3_pct,
    ROUND(op_profit / 100000, 1) AS op_profit_lakhs
FROM y
ORDER BY business_year;
-- Interpretation: Gross Revenue grew +32.4% YoY yet CM3 fell ₹2.3L (23.1% -> 16.8%, -6.3 pp) and Operating Profit flipped from +₹10.2L to -₹11.2L.
-- Four compounding leaks caused it: discount creep (+4.5 pp), surging Meta CAC/spend (+51%), Q-Comm fee mix shift, and Tier-2 RTO shipping drag.
