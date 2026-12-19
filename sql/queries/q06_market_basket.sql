-- ============================================================================
-- Q06: Which products are frequently bought together?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Self-join order_items on order_id with a.product_id < b.product_id (eliminates A-B / B-A dupes),
--           then calculate Support, Confidence (A->B), and Lift = P(A,B) / (P(A) * P(B)).
-- Expected Output: Top 15 co-purchased pairs ranked by Lift (min 150 co-orders).
-- ============================================================================
USE velora_bi;

WITH placed_items AS (
    SELECT oi.order_id, oi.product_id
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status IN ('Completed', 'Returned', 'RTO')
),
tot AS (
    SELECT COUNT(DISTINCT order_id) AS n_orders FROM placed_items
),
prod_cnt AS (
    SELECT product_id, COUNT(DISTINCT order_id) AS ord_cnt
    FROM placed_items
    GROUP BY product_id
),
pairs AS (
    SELECT
        a.product_id AS prod_a,
        b.product_id AS prod_b,
        COUNT(DISTINCT a.order_id) AS pair_orders
    FROM placed_items a
    JOIN placed_items b ON a.order_id = b.order_id AND a.product_id < b.product_id
    GROUP BY a.product_id, b.product_id
    HAVING COUNT(DISTINCT a.order_id) >= 150
)
SELECT
    p.prod_a,
    pa.product_name AS name_a,
    p.prod_b,
    pb.product_name AS name_b,
    p.pair_orders,
    ROUND(100.0 * p.pair_orders / t.n_orders, 2) AS support_pct,
    ROUND(100.0 * p.pair_orders / ca.ord_cnt, 1) AS conf_a_to_b_pct,
    ROUND((p.pair_orders * 1.0 * t.n_orders) / (ca.ord_cnt * cb.ord_cnt), 2) AS lift
FROM pairs p
CROSS JOIN tot t
JOIN prod_cnt ca ON p.prod_a = ca.product_id
JOIN prod_cnt cb ON p.prod_b = cb.product_id
JOIN products pa ON p.prod_a = pa.product_id
JOIN products pb ON p.prod_b = pb.product_id
ORDER BY lift DESC
LIMIT 15;
-- Interpretation: Skincare routine pairings show strong lift (>1.5x–3x), led by Cleanser+Toner, Vit C+Sunscreen, Niacinamide+Moisturizer, and Salicylic+Gel Moisturizer.
-- Note `a.product_id < b.product_id` avoids counting (A,B) and (B,A) twice or pairing a SKU with itself!
