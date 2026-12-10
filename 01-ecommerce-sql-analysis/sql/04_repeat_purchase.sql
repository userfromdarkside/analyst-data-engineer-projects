-- 04_repeat_purchase.sql
-- How much of the business comes from repeat customers?

WITH per_customer AS (
    SELECT
        customer_unique_id,
        COUNT(*)         AS orders,
        SUM(order_value) AS revenue
    FROM order_facts
    GROUP BY customer_unique_id
)
SELECT
    CASE WHEN orders = 1 THEN '1 order'
         WHEN orders = 2 THEN '2 orders'
         ELSE '3+ orders' END                                 AS customer_group,
    COUNT(*)                                                  AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)        AS pct_of_customers,
    ROUND(SUM(revenue), 2)                                    AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS pct_of_revenue,
    ROUND(SUM(revenue) / COUNT(*), 2)                         AS revenue_per_customer
FROM per_customer
GROUP BY 1
ORDER BY 1;
