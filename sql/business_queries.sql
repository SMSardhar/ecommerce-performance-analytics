-- ============================================================================
-- E-Commerce Performance Analytics — Business SQL Queries Reference
-- Database: ecommerce_analytics_db
-- Covers: GROUP BY, HAVING, JOINs, Subqueries, CTEs, CASE WHEN, Window Functions
-- ============================================================================

USE ecommerce_analytics_db;

-- ----------------------------------------------------------------------------
-- 1. BUSINESS OVERVIEW
-- ----------------------------------------------------------------------------

-- 1.1 Platform-Wide Executive KPIs
SELECT
    ROUND(SUM(total_order_value), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_unique_id) AS total_unique_customers,
    ROUND(AVG(total_order_value), 2) AS avg_order_value,
    ROUND(AVG(avg_review_score), 2) AS avg_review_score
FROM order_features;

-- 1.2 Order Volume Breakdown by Status (GROUP BY + ORDER BY)
SELECT
    order_status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- 1.3 Payment Method Breakdown (Aggregations: COUNT, SUM, AVG)
SELECT
    payment_type,
    COUNT(*) AS total_payments,
    ROUND(SUM(payment_value), 2) AS total_amount,
    ROUND(AVG(payment_value), 2) AS avg_payment
FROM order_payments
GROUP BY payment_type
ORDER BY total_amount DESC;

-- ----------------------------------------------------------------------------
-- 2. SALES ANALYSIS (CTE, Multi-Table JOIN, HAVING)
-- ----------------------------------------------------------------------------

-- 2.1 Monthly Revenue Trend for Delivered Orders (CTE)
WITH monthly_sales AS (
    SELECT
        LEFT(order_purchase_timestamp, 7) AS order_month,
        COUNT(DISTINCT order_id) AS total_orders,
        ROUND(SUM(total_order_value), 2) AS monthly_revenue
    FROM order_features
    WHERE order_status = 'delivered'
    GROUP BY order_month
)
SELECT
    order_month,
    total_orders,
    monthly_revenue
FROM monthly_sales
ORDER BY order_month;

-- 2.2 Top 10 Product Categories by Revenue with 50+ Orders (JOIN + HAVING)
SELECT
    ct.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY ct.product_category_name_english
HAVING COUNT(DISTINCT oi.order_id) >= 50
ORDER BY total_revenue DESC
LIMIT 10;

-- 2.3 Top 10 States by Delivered Revenue
SELECT
    customer_state AS state,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(total_order_value), 2) AS total_revenue
FROM order_features
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY total_revenue DESC
LIMIT 10;

-- ----------------------------------------------------------------------------
-- 3. CUSTOMER ANALYSIS (CTE + Subquery)
-- ----------------------------------------------------------------------------

-- 3.1 Repeat vs. One-Time Customers
SELECT
    CASE
        WHEN is_repeat_customer = 1 THEN 'Repeat Customer'
        ELSE 'New / One-Time Customer'
    END AS customer_type,
    COUNT(*) AS customer_count
FROM customer_features
GROUP BY customer_type;

-- 3.2 States with More Than 1,000 Unique Customers (CTE)
WITH state_customers AS (
    SELECT
        customer_state,
        COUNT(DISTINCT customer_unique_id) AS total_customers
    FROM customers
    GROUP BY customer_state
)
SELECT *
FROM state_customers
WHERE total_customers > 1000
ORDER BY total_customers DESC;

-- 3.3 Top 10 High-Value Customers Spending Above Platform Average (Subquery)
SELECT
    customer_unique_id,
    customer_state,
    customer_order_count,
    ROUND(customer_total_spending, 2) AS total_spending,
    ROUND(average_order_value, 2) AS avg_order_value
FROM customer_features
WHERE customer_total_spending > (
    SELECT AVG(customer_total_spending) FROM customer_features
)
ORDER BY total_spending DESC
LIMIT 10;

-- ----------------------------------------------------------------------------
-- 4. SELLER & PRODUCT ANALYSIS (Window Function: RANK)
-- ----------------------------------------------------------------------------

-- 4.1 Top 10 Sellers Ranked by Revenue (Window Function)
SELECT
    RANK() OVER (ORDER BY seller_revenue DESC) AS seller_rank,
    seller_id,
    seller_order_count,
    seller_items_sold,
    ROUND(seller_revenue, 2) AS total_revenue,
    ROUND(seller_avg_rating, 2) AS avg_rating
FROM seller_features
ORDER BY seller_revenue DESC
LIMIT 10;

-- ----------------------------------------------------------------------------
-- 5. DELIVERY & CUSTOMER EXPERIENCE ANALYSIS (CASE WHEN)
-- ----------------------------------------------------------------------------

-- 5.1 On-Time vs. Delayed Orders and Average Review Score
SELECT
    delivery_status,
    COUNT(*) AS total_orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(AVG(avg_review_score), 2) AS avg_review_score
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed')
GROUP BY delivery_status;

-- 5.2 Slowest States by Average Delivery Days (100+ Delivered Orders)
SELECT
    customer_state AS state,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_rate_pct
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed')
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY avg_delivery_days DESC
LIMIT 10;

-- 5.3 Impact of Delivery Delay Severity on Customer Ratings
SELECT
    CASE
        WHEN delivery_delay <= 0 THEN 'On-Time / Early'
        WHEN delivery_delay BETWEEN 1 AND 5 THEN '1-5 Days Late'
        WHEN delivery_delay BETWEEN 6 AND 15 THEN '6-15 Days Late'
        ELSE '15+ Days Late'
    END AS delay_group,
    COUNT(*) AS total_orders,
    ROUND(AVG(avg_review_score), 2) AS avg_rating
FROM order_features
WHERE delivery_delay IS NOT NULL
  AND avg_review_score IS NOT NULL
GROUP BY delay_group;
