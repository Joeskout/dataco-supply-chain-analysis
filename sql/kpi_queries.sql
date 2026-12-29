-- 1. Late delivery rate and profit by shipping mode
SELECT
    shipping_mode,
    COUNT(*) AS total_orders,
    ROUND(AVG(late_delivery_risk) * 100.0, 2) AS late_delivery_pct,
    ROUND(SUM(order_profit_per_order), 2) AS total_profit
FROM orders
GROUP BY shipping_mode
ORDER BY late_delivery_pct DESC;

-- 2. Top 10 product categories by revenue and margin
SELECT
    category_name,
    COUNT(*) AS order_lines,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(order_profit_per_order), 2) AS total_profit,
    ROUND(AVG(late_delivery_risk) * 100.0, 2) AS late_delivery_pct
FROM orders
GROUP BY category_name
ORDER BY total_sales DESC
LIMIT 10;

-- 3. ABC classification by cumulative revenue (Pareto 80/15/5)
WITH cat_sales AS (
    SELECT
        category_name,
        SUM(sales) AS revenue
    FROM orders
    GROUP BY category_name
),
ranked AS (
    SELECT
        category_name,
        revenue,
        SUM(revenue) OVER () AS grand_total,
        SUM(revenue) OVER (ORDER BY revenue DESC) AS running_total
    FROM cat_sales
)
SELECT
    category_name,
    ROUND(revenue, 2) AS revenue,
    ROUND((running_total * 100.0) / grand_total, 2) AS cumulative_pct,
    CASE
        WHEN (running_total * 100.0) / grand_total <= 80.0 THEN 'A'
        WHEN (running_total * 100.0) / grand_total <= 95.0 THEN 'B'
        ELSE 'C'
    END AS abc_class
FROM ranked
ORDER BY revenue DESC;
