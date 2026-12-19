-- ============================================================================
-- Velora Beauty — Advanced SQL Queries (Module 5)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Covers: CTE P&L bridge, MoM LAG, ROW_NUMBER, DATEDIFF gaps, cohort retention, NTILE.
-- ============================================================================
USE velora_bi;

-- A1. Full Revenue-to-Operating-Profit P&L Bridge (Year 1 vs Year 2)
-- Business Question: Build a clean management P&L waterfall from GMV to Operating Profit.
-- Approach: Aggregate v_monthly_pnl by business_year using CTEs, then unpivot lines with UNION ALL.
WITH y AS (
    SELECT
        business_year,
        SUM(gmv) AS gmv,
        SUM(discount_amount) AS discount_amt,
        SUM(gross_revenue) AS gross_rev,
        SUM(realised_net_rev) AS net_rev,
        SUM(net_cogs) AS net_cogs,
        SUM(gross_profit) AS gp,
        SUM(channel_fee) AS ch_fee,
        SUM(shipping_total) AS ship_tot,
        SUM(pkg_and_pg) AS pkg_pg,
        SUM(cm2) AS cm2,
        SUM(marketing_spend) AS mkt_spend,
        SUM(cm3) AS cm3,
        SUM(fixed_costs) AS fixed_costs,
        SUM(operating_profit) AS op_profit
    FROM v_monthly_pnl
    GROUP BY business_year
)
SELECT 'GMV (incl. GST)' AS line_item, ROUND(SUM(CASE WHEN business_year='Year 1' THEN gmv END),0) AS year_1, ROUND(SUM(CASE WHEN business_year='Year 2' THEN gmv END),0) AS year_2 FROM y
UNION ALL SELECT 'Gross Revenue', ROUND(SUM(CASE WHEN business_year='Year 1' THEN gross_rev END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN gross_rev END),0) FROM y
UNION ALL SELECT 'Realised Net Revenue', ROUND(SUM(CASE WHEN business_year='Year 1' THEN net_rev END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN net_rev END),0) FROM y
UNION ALL SELECT 'Gross Profit', ROUND(SUM(CASE WHEN business_year='Year 1' THEN gp END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN gp END),0) FROM y
UNION ALL SELECT 'Pre-Mktg CM2', ROUND(SUM(CASE WHEN business_year='Year 1' THEN cm2 END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN cm2 END),0) FROM y
UNION ALL SELECT 'Marketing Spend', ROUND(SUM(CASE WHEN business_year='Year 1' THEN -mkt_spend END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN -mkt_spend END),0) FROM y
UNION ALL SELECT 'Contribution Profit (CM3)', ROUND(SUM(CASE WHEN business_year='Year 1' THEN cm3 END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN cm3 END),0) FROM y
UNION ALL SELECT 'Fixed Operating Costs', ROUND(SUM(CASE WHEN business_year='Year 1' THEN -fixed_costs END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN -fixed_costs END),0) FROM y
UNION ALL SELECT 'Operating Profit', ROUND(SUM(CASE WHEN business_year='Year 1' THEN op_profit END),0), ROUND(SUM(CASE WHEN business_year='Year 2' THEN op_profit END),0) FROM y;
-- Interpretation: Classic board waterfall exposes where +32% top-line growth leaks away before reaching bottom-line profit.

-- A2. Month-over-Month Growth & Rolling 3-Month CM3 % (LAG + Window Frame)
-- Business Question: Which months saw the sharpest MoM revenue jumps and CM3 margin drops?
-- Approach: LAG() pulls prior month; AVG() OVER ROWS BETWEEN 2 PRECEDING AND CURRENT ROW smooths noise.
SELECT
    ym,
    placed_orders,
    ROUND(realised_net_rev, 0) AS net_rev,
    ROUND(100.0 * (realised_net_rev - LAG(realised_net_rev) OVER (ORDER BY ym))
        / NULLIF(LAG(realised_net_rev) OVER (ORDER BY ym), 0), 1) AS mom_net_rev_pct,
    ROUND(100.0 * cm3_margin_pct, 1) AS cm3_pct,
    ROUND(100.0 * AVG(cm3_margin_pct) OVER (ORDER BY ym ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS rolling_3m_cm3_pct
FROM v_monthly_pnl
ORDER BY ym;
-- Interpretation: Festive months jump sharply MoM while rolling 3-month CM3 % reveals the persistent downward margin trend.

-- A3. Customer Order Sequence & Days Between Orders (ROW_NUMBER + LAG + DATEDIFF)
-- Business Question: What is the typical replenishment interval between Order 1→2 and Order 2→3?
-- Approach: Rank each customer's completed orders chronologically and diff consecutive order dates.
WITH seq AS (
    SELECT
        customer_id,
        order_date,
        sales_channel,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS ord_num,
        DATEDIFF(order_date, LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id)) AS days_since_prev
    FROM orders
    WHERE order_status = 'Completed'
)
SELECT
    ord_num,
    COUNT(*) AS orders,
    ROUND(AVG(days_since_prev), 1) AS avg_days_gap,
    MIN(days_since_prev) AS min_gap,
    MAX(days_since_prev) AS max_gap
FROM seq
WHERE ord_num BETWEEN 2 AND 5
GROUP BY ord_num
ORDER BY ord_num;
-- Interpretation: Average replenishment hovers around ~45–55 days — ideal timing for WhatsApp/email reorder nudges at Day 38–42.

-- A4. Cohort Retention Matrix (Months M0–M6, Acquisition-Month Cohorts)
-- Business Question: What % of each acquisition cohort returns to place a completed order in M1..M6?
-- Approach: Compute month_offset via TIMESTAMPDIFF(MONTH) and divide active cohort buyers by M0 cohort size.
WITH cohorts AS (
    SELECT customer_id, DATE_FORMAT(acquisition_date, '%Y-%m') AS cohort_month,
           DATE_FORMAT(acquisition_date, '%Y-%m-01') AS cohort_start
    FROM customer_acquisition
),
activity AS (
    SELECT
        c.cohort_month,
        TIMESTAMPDIFF(MONTH, STR_TO_DATE(c.cohort_start, '%Y-%m-%d'),
                      STR_TO_DATE(CONCAT(DATE_FORMAT(o.order_date, '%Y-%m'), '-01'), '%Y-%m-%d')) AS m_offset,
        o.customer_id
    FROM cohorts c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'Completed'
),
cohort_sz AS (
    SELECT cohort_month, COUNT(*) AS cohort_size FROM cohorts GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    cs.cohort_size,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.m_offset = 1 THEN a.customer_id END) / cs.cohort_size, 1) AS m1_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.m_offset = 2 THEN a.customer_id END) / cs.cohort_size, 1) AS m2_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.m_offset = 3 THEN a.customer_id END) / cs.cohort_size, 1) AS m3_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.m_offset = 4 THEN a.customer_id END) / cs.cohort_size, 1) AS m4_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.m_offset = 5 THEN a.customer_id END) / cs.cohort_size, 1) AS m5_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.m_offset = 6 THEN a.customer_id END) / cs.cohort_size, 1) AS m6_pct
FROM activity a
JOIN cohort_sz cs ON a.cohort_month = cs.cohort_month
WHERE a.cohort_month <= '2026-05'
GROUP BY a.cohort_month, cs.cohort_size
ORDER BY a.cohort_month;
-- Interpretation: Mature cohorts peak around M1–M2 replenishment before decaying; watch right-censoring (only <=2026-05 has full M6!).

-- A5. Customer Value Deciles (NTILE(10) on Historical Net CLV)
-- Business Question: How concentrated is lifetime profit across customer deciles?
-- Approach: Partition all 40,000 customers into 10 equal buckets using NTILE(10) ordered by historical_net_clv DESC.
WITH dec AS (
    SELECT
        customer_id,
        historical_net_clv,
        lifetime_cm2,
        NTILE(10) OVER (ORDER BY historical_net_clv DESC) AS clv_decile
    FROM v_customer_ltv
)
SELECT
    clv_decile,
    COUNT(*) AS customers,
    ROUND(AVG(historical_net_clv), 2) AS avg_net_clv,
    ROUND(SUM(historical_net_clv), 0) AS total_net_clv,
    ROUND(100.0 * SUM(lifetime_cm2) / NULLIF((SELECT SUM(lifetime_cm2) FROM v_customer_ltv), 0), 1) AS share_of_cm2_pct
FROM dec
GROUP BY clv_decile
ORDER BY clv_decile;
-- Interpretation: Top 10–20% of customers generate the vast majority of CM2 profit while bottom deciles are net negative after CAC.
