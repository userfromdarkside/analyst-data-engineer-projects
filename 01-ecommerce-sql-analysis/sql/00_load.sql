-- 00_load.sql
-- Loads the raw CSVs into DuckDB and builds one clean, order-level fact view
-- that every analysis query reads from.

CREATE OR REPLACE TABLE orders      AS SELECT * FROM read_csv_auto('data/raw/olist_orders_dataset.csv');
CREATE OR REPLACE TABLE customers   AS SELECT * FROM read_csv_auto('data/raw/olist_customers_dataset.csv');
CREATE OR REPLACE TABLE order_items AS SELECT * FROM read_csv_auto('data/raw/olist_order_items_dataset.csv');
CREATE OR REPLACE TABLE payments    AS SELECT * FROM read_csv_auto('data/raw/olist_order_payments_dataset.csv');
CREATE OR REPLACE TABLE reviews     AS SELECT * FROM read_csv_auto('data/raw/olist_order_reviews_dataset.csv');
CREATE OR REPLACE TABLE products    AS SELECT * FROM read_csv_auto('data/raw/olist_products_dataset.csv');
CREATE OR REPLACE TABLE sellers     AS SELECT * FROM read_csv_auto('data/raw/olist_sellers_dataset.csv');
CREATE OR REPLACE TABLE category_translation
                                    AS SELECT * FROM read_csv_auto('data/raw/product_category_name_translation.csv');

-- Scope decisions (see README, "Scope and definitions"):
--   * delivered orders only, so revenue is revenue the business actually kept
--   * Jan 2017 - Aug 2018, the months with complete data
--   * a customer is customer_unique_id (customer_id changes on every order)
CREATE OR REPLACE VIEW order_facts AS
WITH item_totals AS (
    SELECT
        order_id,
        COUNT(*)           AS items,
        SUM(price)         AS item_value,
        SUM(freight_value) AS freight_value
    FROM order_items
    GROUP BY order_id
),
review_scores AS (
    -- a few orders have more than one review; average them to keep one row per order
    SELECT order_id, AVG(review_score) AS review_score
    FROM reviews
    GROUP BY order_id
)
SELECT
    o.order_id,
    c.customer_unique_id,
    c.customer_state,
    o.order_purchase_timestamp                             AS purchased_at,
    CAST(DATE_TRUNC('month', o.order_purchase_timestamp) AS DATE) AS order_month,
    o.order_delivered_customer_date                        AS delivered_at,
    o.order_estimated_delivery_date                        AS estimated_at,
    i.items,
    i.item_value,
    i.freight_value,
    i.item_value + i.freight_value                         AS order_value,
    r.review_score
FROM orders o
JOIN customers c      USING (customer_id)
JOIN item_totals i    USING (order_id)
LEFT JOIN review_scores r USING (order_id)
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp >= TIMESTAMP '2017-01-01'
  AND o.order_purchase_timestamp <  TIMESTAMP '2018-09-01';
