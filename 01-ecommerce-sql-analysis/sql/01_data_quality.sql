-- 01_data_quality.sql
-- Checks run before any analysis. Each row is one check; "issues" should be 0
-- or explained in the README.

SELECT 'orders: total rows' AS check_name, COUNT(*) AS issues_or_count, 'info' AS kind FROM orders
UNION ALL
SELECT 'orders: duplicate order_id', COUNT(*) - COUNT(DISTINCT order_id), 'check' FROM orders
UNION ALL
SELECT 'orders: no matching customer', COUNT(*), 'check'
FROM orders o LEFT JOIN customers c USING (customer_id) WHERE c.customer_id IS NULL
UNION ALL
SELECT 'orders: no order items', COUNT(*), 'check'
FROM orders o WHERE NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id = o.order_id)
UNION ALL
SELECT 'delivered orders: missing delivery date', COUNT(*), 'check'
FROM orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NULL
UNION ALL
SELECT 'order items: price <= 0', COUNT(*), 'check' FROM order_items WHERE price <= 0
UNION ALL
SELECT 'order items: product not in products table', COUNT(*), 'check'
FROM order_items i LEFT JOIN products p USING (product_id) WHERE p.product_id IS NULL
UNION ALL
SELECT 'products: missing category', COUNT(*), 'check' FROM products WHERE product_category_name IS NULL
UNION ALL
SELECT 'orders: more than one review', COUNT(*), 'check'
FROM (SELECT order_id FROM reviews GROUP BY order_id HAVING COUNT(*) > 1)
UNION ALL
SELECT 'delivered orders: paid amount differs from items + freight by > 1.00', COUNT(*), 'check'
FROM (
    SELECT o.order_id
    FROM orders o
    JOIN (SELECT order_id, SUM(price + freight_value) AS billed FROM order_items GROUP BY 1) i USING (order_id)
    JOIN (SELECT order_id, SUM(payment_value) AS paid FROM payments GROUP BY 1) p USING (order_id)
    WHERE o.order_status = 'delivered' AND ABS(i.billed - p.paid) > 1.00
)
UNION ALL
SELECT 'order_facts: rows in analysis scope', COUNT(*), 'info' FROM order_facts
UNION ALL
SELECT 'order_facts: distinct customers in scope', COUNT(DISTINCT customer_unique_id), 'info' FROM order_facts;
