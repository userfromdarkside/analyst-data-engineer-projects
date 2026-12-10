-- 08_state_performance.sql
-- Performance by customer state: demand, basket size, freight burden and
-- delivery experience.

SELECT
    customer_state,
    COUNT(*)                                                  AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS pct_of_orders,
    ROUND(SUM(order_value), 2)                                AS revenue,
    ROUND(AVG(order_value), 2)                                AS avg_order_value,
    ROUND(100.0 * SUM(freight_value) / SUM(order_value), 1)   AS freight_pct_of_order_value,
    ROUND(AVG(DATE_DIFF('day', CAST(purchased_at AS DATE), CAST(delivered_at AS DATE))), 1) AS avg_delivery_days,
    ROUND(100.0 * AVG(CASE WHEN CAST(delivered_at AS DATE) > CAST(estimated_at AS DATE)
                           THEN 1 ELSE 0 END), 1)             AS late_pct,
    ROUND(AVG(review_score), 2)                               AS avg_review_score
FROM order_facts
WHERE delivered_at IS NOT NULL
GROUP BY customer_state
ORDER BY revenue DESC;
