-- 03_cohort_retention.sql
-- Monthly acquisition cohorts: of the customers who first bought in month X,
-- what share ordered again 1, 2, ... 6 months later?

WITH first_order AS (
    SELECT customer_unique_id, MIN(order_month) AS cohort_month
    FROM order_facts
    GROUP BY customer_unique_id
),
activity AS (
    SELECT DISTINCT
        f.cohort_month,
        o.customer_unique_id,
        DATE_DIFF('month', f.cohort_month, o.order_month) AS months_since_first
    FROM order_facts o
    JOIN first_order f USING (customer_unique_id)
),
cohort_size AS (
    SELECT cohort_month, COUNT(*) AS cohort_customers
    FROM first_order
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    s.cohort_customers,
    a.months_since_first,
    COUNT(*)                                        AS active_customers,
    ROUND(100.0 * COUNT(*) / s.cohort_customers, 2) AS retention_pct
FROM activity a
JOIN cohort_size s USING (cohort_month)
WHERE a.months_since_first BETWEEN 0 AND 6
  AND a.cohort_month <= DATE '2018-02-01'   -- only cohorts with a full 6 months of follow-up
GROUP BY a.cohort_month, s.cohort_customers, a.months_since_first
ORDER BY a.cohort_month, a.months_since_first;
