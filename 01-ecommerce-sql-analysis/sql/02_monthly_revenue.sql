-- 02_monthly_revenue.sql
-- Monthly orders, revenue and average order value, with month-on-month growth
-- and a 3-month rolling average to smooth out the November spike.

WITH monthly AS (
    SELECT
        order_month,
        COUNT(*)                           AS orders,
        COUNT(DISTINCT customer_unique_id) AS customers,
        SUM(order_value)                   AS revenue,
        AVG(order_value)                   AS avg_order_value
    FROM order_facts
    GROUP BY order_month
)
SELECT
    order_month,
    orders,
    customers,
    ROUND(revenue, 2)         AS revenue,
    ROUND(avg_order_value, 2) AS avg_order_value,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY order_month))
          / LAG(revenue) OVER (ORDER BY order_month), 1) AS revenue_mom_pct,
    ROUND(AVG(revenue) OVER (ORDER BY order_month
                             ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS revenue_3m_avg
FROM monthly
ORDER BY order_month;
