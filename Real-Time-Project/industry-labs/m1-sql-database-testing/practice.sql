-- Module 1 practice queries. Run them all:  python query.py --file practice.sql
-- Each query answers a question a tester asks. Lines starting with -- are comments.

-- Q1. Which products are there? (SELECT, ORDER BY)
SELECT id, name, category, price, stock FROM products ORDER BY id;

-- Q2. Which products are out of stock or nearly out (WHERE, OR)?
SELECT name, stock FROM products WHERE stock = 0 OR stock < 5;

-- Q3. Final Sale items (they cannot be returned), cheapest first
SELECT name, price FROM products WHERE final_sale = 1 ORDER BY price;

-- Q4. Search like the app does: names containing "mouse" (LIKE is case-insensitive for English letters in SQLite)
SELECT name FROM products WHERE name LIKE '%mouse%';

-- Q5. How many products in each category, and the average price? (GROUP BY, aggregates)
SELECT category, COUNT(*) AS products, ROUND(AVG(price), 2) AS avg_price FROM products GROUP BY category ORDER BY products DESC;

-- Q6. Categories with more than 2 products (HAVING filters groups; WHERE filters rows)
SELECT category, COUNT(*) AS products FROM products GROUP BY category HAVING COUNT(*) > 2;

-- Q7. Every order with the customer's name (INNER JOIN)
SELECT o.number, u.name, o.status, o.total FROM orders o JOIN users u ON u.id = o.user_id ORDER BY o.number;

-- Q8. Every customer and how many orders they have, including customers with none (LEFT JOIN)
SELECT u.email, COUNT(o.id) AS orders FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE u.role = 'customer' GROUP BY u.id ORDER BY orders DESC, u.email;

-- Q9. What did each order contain? (three tables)
SELECT o.number, oi.name, oi.quantity, oi.price, oi.quantity * oi.price AS line_total FROM orders o JOIN order_items oi ON oi.order_id = o.id ORDER BY o.number;

-- Q10. Revenue by status (CASE turns values into groups)
SELECT CASE WHEN status = 'Cancelled' THEN 'cancelled' ELSE 'counts as revenue' END AS kind, COUNT(*) AS orders, ROUND(SUM(total), 2) AS amount FROM orders GROUP BY kind;

-- Q11. Orders that used the FIRST10 coupon, and the discount given
SELECT number, subtotal, discount, total FROM orders WHERE coupon = 'FIRST10';

-- Q12. Products that were never ordered (subquery with NOT IN)
SELECT name FROM products WHERE id NOT IN (SELECT product_id FROM order_items) ORDER BY name;

-- Q13. Delivered orders with no delivery date: should be none (a data check)
SELECT number, status, delivered_at FROM orders WHERE status = 'Delivered' AND delivered_at IS NULL;

-- Q14. Accounts with failed logins, and locked accounts
SELECT email, failed_logins, locked FROM users WHERE failed_logins > 0 OR locked = 1;

-- Q15. The average rating of each reviewed product (JOIN + GROUP BY)
SELECT p.name, COUNT(r.id) AS reviews, ROUND(AVG(r.rating), 1) AS avg_rating FROM products p JOIN reviews r ON r.product_id = p.id GROUP BY p.id;
