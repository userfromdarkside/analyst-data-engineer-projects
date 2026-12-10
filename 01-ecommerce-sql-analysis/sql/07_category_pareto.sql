-- 07_category_pareto.sql
-- Revenue by product category with cumulative share (Pareto): how many
-- categories does it take to reach 80% of item revenue?

WITH category_revenue AS (
    SELECT
        COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
        COUNT(DISTINCT i.order_id) AS orders,
        SUM(i.price)               AS revenue,
        AVG(f.review_score)        AS avg_review_score
    FROM order_items i
    JOIN order_facts f USING (order_id)          -- keeps the same scope as every other query
    JOIN products p    USING (product_id)
    LEFT JOIN category_translation t USING (product_category_name)
    GROUP BY 1
)
SELECT
    ROW_NUMBER() OVER (ORDER BY revenue DESC)                   AS revenue_rank,
    category,
    orders,
    ROUND(revenue, 2)                                           AS revenue,
    ROUND(100.0 * revenue / SUM(revenue) OVER (), 2)            AS pct_of_revenue,
    ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC
              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
          / SUM(revenue) OVER (), 2)                            AS cumulative_pct,
    ROUND(avg_review_score, 2)                                  AS avg_review_score
FROM category_revenue
ORDER BY revenue DESC;
