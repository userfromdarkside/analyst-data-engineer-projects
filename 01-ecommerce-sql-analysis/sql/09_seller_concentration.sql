-- 09_seller_concentration.sql
-- How concentrated is revenue among sellers? Sellers are ranked by revenue and
-- split into ten equal groups (deciles).

WITH seller_revenue AS (
    SELECT i.seller_id, SUM(i.price) AS revenue, COUNT(DISTINCT i.order_id) AS orders
    FROM order_items i
    JOIN order_facts f USING (order_id)
    GROUP BY i.seller_id
),
ranked AS (
    SELECT *, NTILE(10) OVER (ORDER BY revenue DESC) AS decile
    FROM seller_revenue
)
SELECT
    decile,
    COUNT(*)                                            AS sellers,
    ROUND(SUM(revenue), 2)                              AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS pct_of_revenue,
    ROUND(AVG(revenue), 2)                              AS avg_revenue_per_seller,
    ROUND(AVG(orders), 1)                               AS avg_orders_per_seller
FROM ranked
GROUP BY decile
ORDER BY decile;
