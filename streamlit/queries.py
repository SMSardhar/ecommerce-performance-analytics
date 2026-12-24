# ==========================================================
# 1. BUSINESS OVERVIEW QUERIES
# ==========================================================
OVERVIEW_KPIS = """
SELECT
    ROUND(SUM(total_order_value), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_unique_id) AS total_customers,
    ROUND(AVG(total_order_value), 2) AS avg_order_value,
    ROUND(AVG(avg_review_score), 2) AS avg_review_score
FROM order_features;
"""

TOTAL_SELLERS = """
SELECT COUNT(*) AS total_sellers
FROM sellers;
"""

ORDERS_BY_STATUS = """
SELECT
    order_status,
    COUNT(*) AS order_count
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;
"""

# ==========================================================
# 2. SALES ANALYSIS QUERIES (CTE, JOIN, HAVING)
# ==========================================================
# Uses a CTE to calculate monthly revenue cleanly
MONTHLY_REVENUE = """
WITH monthly_sales AS (
    SELECT
        LEFT(order_purchase_timestamp, 7) AS order_month,
        COUNT(DISTINCT order_id) AS total_orders,
        ROUND(SUM(total_order_value), 2) AS revenue
    FROM order_features
    WHERE order_status = 'delivered'
    GROUP BY order_month
)
SELECT order_month, total_orders, revenue
FROM monthly_sales
ORDER BY order_month;
"""

# Uses JOIN + GROUP BY + HAVING
REVENUE_BY_CATEGORY = """
SELECT
    ct.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY ct.product_category_name_english
HAVING COUNT(DISTINCT oi.order_id) >= 50
ORDER BY revenue DESC;
"""

TOP_SELLING_PRODUCTS = """
SELECT
    oi.product_id,
    ct.product_category_name_english AS category,
    COUNT(*) AS units_sold,
    ROUND(SUM(oi.price), 2) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY oi.product_id, ct.product_category_name_english
ORDER BY units_sold DESC
LIMIT 20;
"""

SALES_BY_STATE = """
SELECT
    customer_state AS state,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(total_order_value), 2) AS revenue
FROM order_features
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY revenue DESC;
"""

# ==========================================================
# 3. CUSTOMER ANALYSIS QUERIES (Subquery)
# ==========================================================
CUSTOMERS_BY_STATE = """
SELECT
    customer_state AS state,
    COUNT(*) AS customer_count
FROM customer_features
GROUP BY customer_state
ORDER BY customer_count DESC;
"""

REPEAT_VS_NEW = """
SELECT
    is_repeat_customer,
    COUNT(*) AS customer_count
FROM customer_features
GROUP BY is_repeat_customer;
"""

CUSTOMER_SPENDING = """
SELECT
    customer_state,
    customer_total_spending
FROM customer_features
WHERE customer_total_spending <= 2000;
"""

# Uses a simple Subquery to find top customers spending above average
TOP_CUSTOMERS = """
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
LIMIT 20;
"""

# ==========================================================
# 4. SELLER & PRODUCT ANALYSIS QUERIES (Window Function)
# ==========================================================
# Uses Window Function RANK() to rank sellers by revenue
TOP_SELLERS = """
SELECT
    RANK() OVER (ORDER BY seller_revenue DESC) AS seller_rank,
    seller_id,
    seller_order_count,
    seller_items_sold,
    ROUND(seller_revenue, 2) AS revenue,
    ROUND(seller_avg_rating, 2) AS avg_rating
FROM seller_features
ORDER BY seller_revenue DESC
LIMIT 20;
"""

CATEGORY_PERFORMANCE = """
SELECT
    ct.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(*) AS items_sold,
    ROUND(AVG(oi.price), 2) AS avg_price,
    ROUND(SUM(oi.price), 2) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
ORDER BY total_sales DESC
LIMIT 20;
"""

# ==========================================================
# 5. DELIVERY ANALYSIS QUERIES
# ==========================================================
DELIVERY_KPIS = """
SELECT
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'On-Time' THEN 1 ELSE 0 END) / COUNT(*), 2) AS ontime_rate_pct
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed');
"""

DELIVERY_STATUS_SUMMARY = """
SELECT
    delivery_status,
    COUNT(*) AS total_orders,
    ROUND(AVG(avg_review_score), 2) AS avg_review_score
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed')
GROUP BY delivery_status;
"""

DELIVERY_BY_STATE = """
SELECT
    customer_state AS state,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_rate_pct
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed')
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY avg_delivery_days DESC;
"""

# ==========================================================
# 6. CUSTOMER EXPERIENCE QUERIES
# ==========================================================
REVIEW_DISTRIBUTION = """
SELECT
    review_score,
    COUNT(*) AS review_count
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;
"""

REVIEWS_BY_CATEGORY = """
SELECT
    ct.product_category_name_english AS category,
    COUNT(*) AS review_count,
    ROUND(AVG(r.review_score), 2) AS avg_rating
FROM order_reviews r
JOIN order_items oi ON r.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
HAVING COUNT(*) >= 100
ORDER BY avg_rating ASC;
"""

RATING_BY_DELAY_BUCKET = """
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
"""
# ==========================================================
# SECTION 7: BUSINESS INSIGHTS (LIVE METRICS)
# ==========================================================
INSIGHT_DELIVERY_SUMMARY = """
SELECT
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 1) AS delayed_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'On-Time' THEN avg_review_score END), 2) AS ontime_rating,
    ROUND(AVG(CASE WHEN delivery_status = 'Delayed' THEN avg_review_score END), 2) AS delayed_rating,
    ROUND(AVG(CASE WHEN delivery_delay > 7 THEN avg_review_score END), 2) AS severe_delay_rating
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed')
  AND avg_review_score IS NOT NULL;
"""

INSIGHT_SLOWEST_STATES = """
SELECT
    customer_state AS state,
    ROUND(AVG(delivery_days), 1) AS avg_days,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Delayed' THEN 1 ELSE 0 END) / COUNT(*), 1) AS delay_rate
FROM order_features
WHERE delivery_status IN ('On-Time', 'Delayed')
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY avg_days DESC
LIMIT 3;
"""

INSIGHT_RETENTION = """
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN is_repeat_customer = 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN is_repeat_customer = 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS onetime_pct,
    ROUND(100.0 * SUM(CASE WHEN is_repeat_customer = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_pct,
    ROUND(AVG(CASE WHEN is_repeat_customer = 1 THEN customer_total_spending END), 2) AS repeat_avg_spend,
    ROUND(AVG(CASE WHEN is_repeat_customer = 0 THEN customer_total_spending END), 2) AS onetime_avg_spend
FROM customer_features;
"""

INSIGHT_SEASONALITY = """
SELECT
    LEFT(order_purchase_timestamp, 7) AS order_month,
    ROUND(SUM(total_order_value), 2) AS revenue,
    COUNT(DISTINCT order_id) AS total_orders
FROM order_features
WHERE order_status = 'delivered'
GROUP BY order_month
ORDER BY order_month;
"""

INSIGHT_PAYMENTS = """
SELECT
    op.payment_type,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_amount,
    ROUND(
        100.0 * COUNT(DISTINCT CASE WHEN o.order_status = 'canceled' THEN o.order_id END)
        / COUNT(DISTINCT o.order_id),
        2
    ) AS cancel_rate_pct
FROM order_payments op
JOIN orders o ON op.order_id = o.order_id
WHERE op.payment_type IS NOT NULL
  AND op.payment_type != 'not_defined'
GROUP BY op.payment_type
HAVING COUNT(DISTINCT o.order_id) >= 50
ORDER BY total_amount DESC;
"""

INSIGHT_REGIONAL = """
SELECT
    customer_state AS state,
    ROUND(SUM(total_order_value), 2) AS revenue
FROM order_features
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY revenue DESC;
"""

INSIGHT_CATEGORY_AOV = """
SELECT
    ct.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    ROUND(SUM(oi.price + oi.freight_value) / COUNT(DISTINCT oi.order_id), 2) AS avg_order_value
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY ct.product_category_name_english
HAVING COUNT(DISTINCT oi.order_id) >= 50
ORDER BY avg_order_value DESC;
"""

INSIGHT_SELLERS = """
SELECT
    seller_revenue,
    seller_avg_rating
FROM seller_features
ORDER BY seller_revenue DESC;
"""
