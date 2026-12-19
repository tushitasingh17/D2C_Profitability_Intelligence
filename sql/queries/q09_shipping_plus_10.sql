-- ============================================================================
-- Q09: What happens to profitability if shipping costs rise 10%?
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS. | Engine: MySQL 8.0+
-- Approach: Recompute CM3 by sales channel and city tier with 1.10 * (shipping + reverse_shipping).
-- Expected Output: Channel x Tier summary showing Base CM3 vs +10% Shipping CM3 and rupee hit.
-- ============================================================================
USE velora_bi;

SELECT
    sales_channel,
    shipping_city_tier,
    COUNT(*) AS orders,
    ROUND(SUM(shipping_cost + reverse_shipping_cost) / 100000, 2) AS base_ship_lakhs,
    ROUND(SUM(cm3) / 100000, 2) AS base_cm3_lakhs,
    ROUND(SUM(cm3 - 0.10 * (shipping_cost + reverse_shipping_cost)) / 100000, 2) AS rev_cm3_lakhs,
    ROUND(-0.10 * SUM(shipping_cost + reverse_shipping_cost) / 100000, 2) AS cm3_delta_lakhs,
    ROUND(100.0 * SUM(cm3) / NULLIF(SUM(realised_net_rev), 0), 1) AS base_cm3_pct,
    ROUND(100.0 * SUM(cm3 - 0.10 * (shipping_cost + reverse_shipping_cost)) / NULLIF(SUM(realised_net_rev), 0), 1) AS rev_cm3_pct
FROM v_order_profitability
GROUP BY sales_channel, shipping_city_tier
ORDER BY cm3_delta_lakhs ASC;
-- Interpretation: A +10% courier cost hike destroys ₹5.29L of 24m profit (pushing Operating Profit from -₹1.0L to -₹6.3L!).
-- Website Tier-1 & Tier-2 orders absorb the biggest rupee hit, hitting thin-margin COD hotspot cities hardest.
