-- 05_rfm_segments.sql
-- RFM segmentation. Because almost every customer has ordered once, frequency
-- is used as a repeat / one-time flag and the quintiles are on recency and spend.

WITH snapshot AS (
    SELECT MAX(CAST(purchased_at AS DATE)) + 1 AS as_of FROM order_facts
),
per_customer AS (
    SELECT
        customer_unique_id,
        DATE_DIFF('day', MAX(CAST(purchased_at AS DATE)), (SELECT as_of FROM snapshot)) AS recency_days,
        COUNT(*)         AS frequency,
        SUM(order_value) AS monetary
    FROM order_facts
    GROUP BY customer_unique_id
),
scored AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,  -- 5 = most recent
        NTILE(5) OVER (ORDER BY monetary ASC)      AS m_score   -- 5 = highest spend
    FROM per_customer
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN frequency >= 2 AND r_score >= 4 THEN '1. Active repeat buyers'
            WHEN frequency >= 2                  THEN '2. Lapsing repeat buyers'
            WHEN r_score >= 4 AND m_score >= 4   THEN '3. New, high spend'
            WHEN r_score >= 4                    THEN '4. New, lower spend'
            WHEN r_score <= 2 AND m_score >= 4   THEN '5. Lapsed, high spend'
            WHEN r_score <= 2                    THEN '6. Lapsed, lower spend'
            ELSE                                      '7. Cooling (3-6 months)'
        END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*)                                                   AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)         AS pct_of_customers,
    ROUND(SUM(monetary), 2)                                    AS revenue,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS pct_of_revenue,
    ROUND(AVG(monetary), 2)                                    AS avg_spend,
    ROUND(AVG(recency_days), 0)                                AS avg_recency_days
FROM segmented
GROUP BY segment
ORDER BY segment;
