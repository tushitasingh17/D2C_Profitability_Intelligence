-- ============================================================================
-- Velora Beauty — Beginner SQL Queries (Module 5)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Covers: totals, filters, GROUP BY, AOV, monthly revenue.
-- ============================================================================
USE velora_bi;

-- B1. Headline business totals (placed orders only)
-- Business Question: How many placed orders, units, and billed Gross Revenue did Velora generate?
-- Approach: Filter orders to placed statuses; avoid joining order_items directly to prevent header duplication.
-- Expected Output: 1 row (placed_orders, total_gmv, total_gross_rev, gross_aov)
SELECT
    COUNT(*) AS placed_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(gross_revenue), 2) AS total_gross_rev,
    ROUND(SUM(gross_revenue) / COUNT(*), 2) AS gross_aov
FROM orders
WHERE order_status IN ('Completed', 'Returned', 'RTO');
-- Interpretation: Placed orders represent active demand excluding pre-dispatch cancels and failed payments.
-- Always check whether AOV is Gross (incl. GST) or Net (ex-GST) before comparing across reports.

-- B2. Order count and Gross Revenue by sales channel
-- Business Question: How do placed orders and AOV split across Website, Marketplace, and Quick-Commerce?
-- Approach: GROUP BY sales_channel with ORDER BY revenue descending.
-- Expected Output: 3 rows (sales_channel, orders, gross_rev, gross_aov, share_pct)
SELECT
    sales_channel,
    COUNT(*) AS orders,
    ROUND(SUM(gross_revenue), 2) AS gross_rev,
    ROUND(AVG(gross_revenue), 2) AS gross_aov,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS order_share_pct
FROM orders
WHERE order_status IN ('Completed', 'Returned', 'RTO')
GROUP BY sales_channel
ORDER BY gross_rev DESC;
-- Interpretation: Website holds the largest share (~59% of placed orders), followed by Marketplace and Quick-Commerce.
-- Quick-Commerce drives smaller baskets quickly, so commission and inward freight erode per-order rupees faster.

-- B3. Monthly placed order count and Gross Revenue trend
-- Business Question: How did Gross Revenue evolve month by month from Dec 2024 to Nov 2026?
-- Approach: Bucket order_date to YYYY-MM via DATE_FORMAT and sort chronologically.
-- Expected Output: 24 rows (ym, orders, gross_rev, avg_discount_pct)
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS ym,
    COUNT(*) AS orders,
    ROUND(SUM(gross_revenue), 2) AS gross_rev,
    ROUND(100.0 * SUM(discount_amount) / NULLIF(SUM(gmv), 0), 1) AS avg_discount_pct
FROM orders
WHERE order_status IN ('Completed', 'Returned', 'RTO')
GROUP BY ym
ORDER BY ym;
-- Interpretation: Revenue ramps smoothly with clear Oct–Nov Diwali festive peaks accompanied by heavier discount depth.
-- Growth in billed revenue alone cannot tell management whether profitability is improving.

-- B4. Payment method mix (Prepaid vs COD)
-- Business Question: What share of placed orders use COD vs each Prepaid rail?
-- Approach: Conditional CASE grouping inside GROUP BY payment_method.
-- Expected Output: 5 rows (payment_method, payment_group, orders, order_pct)
SELECT
    payment_method,
    CASE WHEN payment_method = 'COD' THEN 'COD' ELSE 'Prepaid' END AS payment_group,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS order_pct
FROM orders
WHERE order_status IN ('Completed', 'Returned', 'RTO')
GROUP BY payment_method, payment_group
ORDER BY orders DESC;
-- Interpretation: UPI leads prepaid payments while COD still accounts for ~30.5% of orders overall.
-- COD share must always be sliced by city tier to uncover RTO hotspots hidden by the blended average.

-- B5. Active SKU catalogue snapshot by category
-- Business Question: How many SKUs sit in each category and what is the average MRP vs ex-GST COGS?
-- Approach: Filter active products and compute theoretical single-unit gross margin ex-GST (before discounts).
-- Expected Output: 5 rows (category, sku_count, avg_mrp, avg_cost, list_gm_pct)
SELECT
    category,
    COUNT(*) AS sku_count,
    ROUND(AVG(list_price), 2) AS avg_mrp,
    ROUND(AVG(unit_cost), 2) AS avg_cost,
    ROUND(100.0 * AVG((list_price / (1 + gst_rate) - unit_cost) / (list_price / (1 + gst_rate))), 1) AS avg_list_gm_pct
FROM products
WHERE is_active = 1
GROUP BY category
ORDER BY avg_list_gm_pct DESC;
-- Interpretation: Serums carry the highest ex-GST product margin while Sunscreens have costlier UV-filter COGS.
-- Remember that list gross margin ignores promos, shipping, returns, and ads — always check CM3 in v_sku_profitability.
