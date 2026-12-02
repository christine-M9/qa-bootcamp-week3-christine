-- Day 12: data quality checks on shop.db
-- Each query returns the rows that break the rule. No rows means the rule holds.

-- Rule 1: Every order belongs to a customer that exists.
SELECT o.*
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
WHERE c.id IS NULL;

-- Rule 2: No two customers share an email address.
SELECT email, COUNT(*) AS customers
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;

-- Rule 3: Every order item has a quantity of at least 1.
SELECT *
FROM order_items
WHERE quantity < 1;

-- Rule 4: No product has negative stock.
SELECT *
FROM products
WHERE stock < 0;

-- Rule 4 proof: same query with the condition flipped to stock < 10.
-- It returns rows, so the query works and Rule 4 returns nothing because the data is clean.
SELECT *
FROM products
WHERE stock < 10;

-- Rule 5: Every order has at least one item.
SELECT o.*
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE oi.id IS NULL;

-- Stretch: order total should equal the sum of quantity times unit price.
SELECT o.id, o.total, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS items_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total
HAVING ABS(o.total - SUM(oi.quantity * oi.unit_price)) > 0.005;
