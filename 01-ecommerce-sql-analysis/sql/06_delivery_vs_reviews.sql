-- 06_delivery_vs_reviews.sql
-- Does late delivery hurt review scores? Buckets each order by how its actual
-- delivery date compared with the date the customer was promised.

WITH delivery AS (
    SELECT
        order_id,
        review_score,
        DATE_DIFF('day', CAST(estimated_at AS DATE), CAST(delivered_at AS DATE)) AS days_vs_promise
    FROM order_facts
    WHERE delivered_at IS NOT NULL
      AND review_score IS NOT NULL
)
SELECT
    CASE
        WHEN days_vs_promise <= 0 THEN '1. On time or early'
        WHEN days_vs_promise <= 3 THEN '2. 1-3 days late'
        WHEN days_vs_promise <= 7 THEN '3. 4-7 days late'
        ELSE                           '4. 8+ days late'
    END                                                         AS delivery_bucket,
    COUNT(*)                                                    AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS pct_of_orders,
    ROUND(AVG(review_score), 2)                                 AS avg_review_score,
    ROUND(100.0 * AVG(CASE WHEN review_score <= 2 THEN 1 ELSE 0 END), 1) AS pct_1_or_2_stars
FROM delivery
GROUP BY 1
ORDER BY 1;
