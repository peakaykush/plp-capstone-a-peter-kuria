-- ==============================================================================
-- Duka Electronics Kenya: Master Capstone SQL Queries
-- Database: SQLite (data/duka_retail.db)
-- Author: Peter Kuria | Track A: Retail & E-Commerce Performance
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- Query 1 (Multi-Table JOIN): Category Revenue, COGS, and Gross Margin Mix
-- Business Question: Which product categories drive top-line net revenue versus
-- bottom-line gross profit across the 18-month operating window?
-- ------------------------------------------------------------------------------
SELECT 
    p.category,
    COUNT(o.order_id) AS total_orders,
    SUM(o.quantity) AS units_sold,
    ROUND(SUM(o.net_revenue_kes), 2) AS net_revenue_kes,
    ROUND(SUM(o.gross_profit_kes), 2) AS gross_profit_kes,
    ROUND(SUM(o.gross_profit_kes) * 100.0 / SUM(o.net_revenue_kes), 2) AS gross_margin_pct,
    ROUND(SUM(o.net_revenue_kes) * 100.0 / SUM(SUM(o.net_revenue_kes)) OVER (), 2) AS revenue_share_pct,
    ROUND(SUM(o.gross_profit_kes) * 100.0 / SUM(SUM(o.gross_profit_kes)) OVER (), 2) AS profit_share_pct
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY gross_profit_kes DESC;


-- ------------------------------------------------------------------------------
-- Query 2 (Window Function - LAG & Running Total): Monthly Revenue Trajectory
-- Business Question: What is the month-over-month (MoM) revenue growth rate and
-- seasonal pattern from January 2025 through June 2026?
-- ------------------------------------------------------------------------------
WITH monthly_sales AS (
    SELECT 
        order_month,
        COUNT(order_id) AS order_count,
        COUNT(DISTINCT customer_id) AS active_customers,
        ROUND(SUM(net_revenue_kes), 2) AS monthly_revenue_kes,
        ROUND(SUM(gross_profit_kes), 2) AS monthly_profit_kes
    FROM orders
    GROUP BY order_month
)
SELECT 
    order_month,
    order_count,
    active_customers,
    monthly_revenue_kes,
    monthly_profit_kes,
    COALESCE(LAG(monthly_revenue_kes, 1) OVER (ORDER BY order_month), 0) AS prev_month_revenue_kes,
    CASE 
        WHEN LAG(monthly_revenue_kes, 1) OVER (ORDER BY order_month) IS NULL THEN 0.0
        ELSE ROUND(
            (monthly_revenue_kes - LAG(monthly_revenue_kes, 1) OVER (ORDER BY order_month)) * 100.0
            / LAG(monthly_revenue_kes, 1) OVER (ORDER BY order_month), 2
        )
    END AS mom_growth_pct,
    ROUND(SUM(monthly_revenue_kes) OVER (ORDER BY order_month), 2) AS cumulative_revenue_kes
FROM monthly_sales
ORDER BY order_month ASC;


-- ------------------------------------------------------------------------------
-- Query 3 (Multi-Table JOIN + GROUP BY with HAVING): High-Value VIP Customers
-- Business Question: Which pseudonymised customers have placed at least 10
-- orders AND spent over KES 500,000, and which counties/sources do they belong to?
-- ------------------------------------------------------------------------------
SELECT 
    c.customer_id AS customer_token,
    c.county,
    c.acquisition_source,
    COUNT(o.order_id) AS total_orders,
    SUM(o.quantity) AS total_units,
    ROUND(SUM(o.net_revenue_kes), 2) AS lifetime_spend_kes,
    ROUND(SUM(o.gross_profit_kes), 2) AS lifetime_profit_kes,
    ROUND(AVG(o.net_revenue_kes), 2) AS avg_order_value_kes,
    MAX(o.order_date) AS last_order_date
FROM customers c
INNER JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.county, c.acquisition_source
HAVING COUNT(o.order_id) >= 10 AND SUM(o.net_revenue_kes) >= 500000
ORDER BY lifetime_spend_kes DESC
LIMIT 20;


-- ------------------------------------------------------------------------------
-- Query 4 (GROUP BY with HAVING + Window RANK): Top Performing SKUs by Profit
-- Business Question: Among high-velocity SKUs with at least 400 orders, how do
-- individual products rank on gross profit contribution within their category?
-- ------------------------------------------------------------------------------
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    COUNT(o.order_id) AS order_count,
    SUM(o.quantity) AS units_sold,
    ROUND(SUM(o.net_revenue_kes), 2) AS total_net_revenue_kes,
    ROUND(SUM(o.gross_profit_kes), 2) AS total_gross_profit_kes,
    ROUND(SUM(o.gross_profit_kes) * 100.0 / SUM(o.net_revenue_kes), 2) AS realized_margin_pct,
    RANK() OVER (PARTITION BY p.category ORDER BY SUM(o.gross_profit_kes) DESC) AS category_profit_rank
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
HAVING COUNT(o.order_id) >= 400
ORDER BY total_gross_profit_kes DESC;


-- ------------------------------------------------------------------------------
-- Query 5 (JOIN + Channel Penetration): Branch & Channel Omnichannel Mix
-- Business Question: How do Online vs. In-store order volumes, AOV, and margins
-- differ across Kenya's five regional branches?
-- ------------------------------------------------------------------------------
SELECT 
    o.branch,
    o.channel,
    COUNT(o.order_id) AS order_count,
    ROUND(COUNT(o.order_id) * 100.0 / SUM(COUNT(o.order_id)) OVER (PARTITION BY o.branch), 2) AS branch_channel_share_pct,
    ROUND(SUM(o.net_revenue_kes), 2) AS net_revenue_kes,
    ROUND(AVG(o.net_revenue_kes), 2) AS avg_order_value_kes,
    ROUND(SUM(o.gross_profit_kes) * 100.0 / SUM(o.net_revenue_kes), 2) AS gross_margin_pct
FROM orders o
GROUP BY o.branch, o.channel
ORDER BY o.branch ASC, net_revenue_kes DESC;


-- ------------------------------------------------------------------------------
-- Query 6 (JOIN + Promo Impact Audit): Promotional Discount vs Margin Erosion
-- Business Question: How do promotional orders compare against full-price orders
-- in terms of basket size (units), AOV, discount cost, and realized margin?
-- ------------------------------------------------------------------------------
SELECT 
    CASE WHEN o.promo_applied = 1 THEN 'Promo Campaign' ELSE 'Standard / Non-Promo' END AS promo_status,
    o.channel,
    COUNT(o.order_id) AS order_count,
    ROUND(AVG(o.quantity), 2) AS avg_units_per_order,
    ROUND(AVG(o.discount_pct) * 100, 2) AS avg_discount_pct,
    ROUND(AVG(o.net_revenue_kes), 2) AS avg_order_value_kes,
    ROUND(SUM(o.net_revenue_kes), 2) AS total_net_revenue_kes,
    ROUND(SUM(o.gross_profit_kes) * 100.0 / SUM(o.net_revenue_kes), 2) AS realized_margin_pct
FROM orders o
GROUP BY o.promo_applied, o.channel
ORDER BY promo_status, o.channel;


-- ------------------------------------------------------------------------------
-- Query 7 (Multi-Table JOIN + Acquisition ROI): Customer Value by Acquisition Source
-- Business Question: Which customer acquisition channels deliver the highest
-- customer lifetime value (LTV), repeat order rate, and margin contribution?
-- ------------------------------------------------------------------------------
SELECT 
    c.acquisition_source,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(DISTINCT o.customer_id) AS active_buyers,
    COUNT(o.order_id) AS total_orders,
    ROUND(COUNT(o.order_id) * 1.0 / COUNT(DISTINCT o.customer_id), 2) AS avg_orders_per_buyer,
    ROUND(SUM(o.net_revenue_kes) / COUNT(DISTINCT o.customer_id), 2) AS avg_ltv_revenue_kes,
    ROUND(SUM(o.gross_profit_kes) / COUNT(DISTINCT o.customer_id), 2) AS avg_ltv_profit_kes
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.acquisition_source
ORDER BY avg_ltv_profit_kes DESC;
