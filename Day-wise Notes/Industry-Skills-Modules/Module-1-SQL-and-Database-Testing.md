# Module 1: SQL and Database Testing

AI Test Engineer Course · Industry Skills Modules · Take after Day 36

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Almost every automation and SDET job posting asks for SQL: "validate backend data with SQL queries", "write complex SQL to check business scenarios". Today you learn SQL from zero on ShopEasy's own database, then use it the way testers do at work: run an action in the API or the browser, then look underneath to check that the right rows were written, and write data-quality checks that find broken data.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Tables, keys, SELECT, WHERE, ORDER BY, GROUP BY, HAVING, JOINs, subqueries, NULL, transactions |
| Practice | 30 min | Fifteen queries on ShopEasy's data, each answering a tester's question |
| Hands-on lab | 90 min | 22 automated checks: data quality, API → database and UI → database |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Read a database schema: tables, columns, primary keys and foreign keys.
2. Write SELECT queries with WHERE, ORDER BY, LIMIT, GROUP BY, HAVING, JOIN and subqueries.
3. Explain when a tester checks the database and when they should not.
4. Check from a pytest test what an API call or a browser action wrote to the database.
5. Write data-quality checks that return the rows breaking a rule.
6. Use query parameters (`?`) and a read-only connection, and explain why.

**Before you start.** Days 15 to 17 (Python), 23 (pytest) and 34 to 36 (API tests) done. No new install: Python includes SQLite.

## At work: where today's skill is used

> 🏢 **At work.** A payments team's API returned `"status": "refunded"` and every API test passed. A tester ran one query and found the refund row had been written with the wrong currency, so finance reports were off by 83 times for that customer. The API answer was right; the data was wrong. Since then the team's regression suite checks the database after every money-moving call.

## 1. What a database is

> 💡 **In plain words:** a database is a set of very strict spreadsheets. Each sheet (table) has fixed columns, each row is one thing (one user, one order), and the database refuses rows that break its rules.

ShopEasy keeps everything in one SQLite file (`shopeasy-app/shopeasy.db`). Big companies use PostgreSQL, MySQL, SQL Server or Oracle; the SQL you learn today works on all of them with small differences.

The tables you will use:

| Table | One row is | Important columns |
| --- | --- | --- |
| `users` | a customer or the admin | `id`, `email` (unique), `name`, `password_hash`, `role`, `failed_logins`, `locked` |
| `products` | a product | `id`, `name`, `category`, `price`, `stock`, `final_sale` |
| `reviews` | one review | `product_id` → products, `user_id` → users, `rating`, `comment` |
| `cart_items` | one product in one customer's cart | `user_id`, `product_id`, `quantity` |
| `orders` | one order | `number` (SE-10001), `user_id`, `status`, `subtotal`, `discount`, `delivery_fee`, `total`, `coupon`, `payment_method`, `delivered_at` |
| `order_items` | one line of an order | `order_id` → orders, `product_id`, `name`, `price`, `quantity` |
| `sessions` | one logged-in token | `token`, `user_id`, `expires_at` |

Three words you need:

- **Primary key**: the column that identifies a row, never repeated (`users.id`, `orders.id`).
- **Foreign key**: a column that points to another table's primary key (`orders.user_id` → `users.id`). It is how tables are linked.
- **Schema**: the list of tables, columns, types and rules. ShopEasy's is at the top of `shopeasy_app/db.py`: read it.

## 2. Your first queries

> 💡 **In plain words:** SQL is a question in near-English: "SELECT these columns FROM this table WHERE this is true ORDER BY that".

Set up once:

```bash
cd Real-Time-Project/shopeasy-app
python -m shopeasy_app --reset                    # leave it running
# a second terminal:
cd Real-Time-Project/industry-labs/m1-sql-database-testing
python seed_orders.py                             # six real orders, placed through the API
python query.py "SELECT name, price FROM products ORDER BY price DESC LIMIT 3"
```

`query.py` opens the database **read-only** and prints a table, so you can practise freely. (Prefer a window? [DB Browser for SQLite](https://sqlitebrowser.org/) opens the same file; open it read-only.)

```sql
SELECT name, price FROM products;                        -- two columns, every row
SELECT * FROM products;                                  -- every column (fine to explore; name columns in tests)
SELECT name, stock FROM products WHERE stock < 5;        -- only rows where the condition is true
SELECT name FROM products WHERE category = 'Books' AND price < 800;
SELECT name FROM products WHERE category IN ('Books', 'Home');
SELECT name FROM products WHERE price BETWEEN 500 AND 1500;
SELECT name FROM products WHERE name LIKE '%mouse%';     -- % = any text; case-insensitive for English letters in SQLite
SELECT name, price FROM products ORDER BY price DESC LIMIT 3;   -- the 3 most expensive
SELECT DISTINCT category FROM products;                  -- each value once
```

Text goes in single quotes. `=` compares (there is no `==`). Keywords can be lower case; upper case is a habit that makes queries easier to read.

## 3. Counting and grouping

> 💡 **In plain words:** GROUP BY puts rows into piles (one pile per category), and COUNT, SUM, AVG, MIN and MAX describe each pile.

```sql
SELECT COUNT(*) FROM orders;                                   -- how many rows
SELECT SUM(total), AVG(total), MIN(total), MAX(total) FROM orders;
SELECT category, COUNT(*) AS products, ROUND(AVG(price), 2) AS avg_price
FROM products GROUP BY category;                               -- one result row per category
SELECT category, COUNT(*) FROM products
GROUP BY category HAVING COUNT(*) > 2;                         -- HAVING filters the piles
```

**WHERE or HAVING?** WHERE filters rows **before** grouping; HAVING filters groups **after**. "Categories with more than 2 products" needs HAVING, because the count only exists after grouping.

## 4. JOIN: questions across tables

> 💡 **In plain words:** a JOIN lines up two tables on the column they share, like matching a delivery slip to an invoice by the order number.

```sql
-- INNER JOIN: only orders that have a matching user
SELECT o.number, u.name, o.total
FROM orders o
JOIN users u ON u.id = o.user_id;

-- LEFT JOIN: EVERY customer, with their orders if they have any (NULL if none)
SELECT u.email, COUNT(o.id) AS orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE u.role = 'customer'
GROUP BY u.id;
```

`o` and `u` are short names (aliases). The difference matters for testers:

| Join | Keeps | Tester's use |
| --- | --- | --- |
| `JOIN` (INNER) | rows that match on both sides | "show each order with its customer" |
| `LEFT JOIN` | every row of the left table; NULLs where nothing matches | "customers with no orders", "order items whose order is missing" (orphans) |

Finding orphans, rows pointing at something that no longer exists, is a classic data check:

```sql
SELECT oi.order_id FROM order_items oi
LEFT JOIN orders o ON o.id = oi.order_id
WHERE o.id IS NULL;          -- items whose order does not exist: should return nothing
```

## 5. NULL, subqueries and CASE

- **NULL** means "no value". It is not 0 and not an empty string. Compare with `IS NULL` / `IS NOT NULL`; `= NULL` is never true. `delivered_at` is NULL until an order is delivered.
- **Subquery**: a query inside a query. `SELECT name FROM products WHERE id NOT IN (SELECT product_id FROM order_items)` lists products that were never ordered.
- **CASE**: an if/else in a query. `CASE WHEN status = 'Cancelled' THEN 'cancelled' ELSE 'revenue' END`.

## 6. Changing data, and why testers rarely do

```sql
INSERT INTO products (name, category, price, stock, description) VALUES ('Pen', 'Home', 20, 100, 'Blue ink');
UPDATE products SET stock = 0 WHERE id = 4;
DELETE FROM cart_items WHERE user_id = 7;
```

You need to read these, and sometimes a test-data script uses them. But in tests, **create data through the API or UI**, the way a real user does. Inserting rows directly skips the app's rules (validation, stock, coupons), so your test checks a situation that can never really happen, and hides bugs. ShopEasy's `seed_orders.py` places orders through the API for exactly this reason.

**Transactions.** A transaction groups changes so they all happen or none do. Placing an order writes `orders`, `order_items`, `products.stock` and empties `cart_items`: if one step fails, the database rolls all of them back. Today's lab checks this: a refused order must leave no half-written data.

## 7. When should a tester check the database?

| Check the database when | Do not, when |
| --- | --- |
| The API or UI cannot show the value (password hashes, failed-login counters, audit rows) | The API already returns the value: test the API, it is the contract |
| Money, stock or anything finance reports read | You would need to know internal details that change every sprint |
| Testing a migration, an import, or a batch job (ETL) | You would write to the database to "set up" a state the app could not reach |
| Hunting for broken data (orphans, duplicates, totals that do not add up) | You have no read-only access: ask for it, never use production write access |

Rules that keep database checks safe and stable:

1. **Read-only connection** (`mode=ro` in SQLite; a read-only user on real servers).
2. **Placeholders, never string formatting**: `db.one("SELECT * FROM users WHERE email = ?", (email,))`. Building SQL with f-strings is how SQL injection happens (Day 40), even in test code.
3. **Name the columns you check**, so a new column does not break the test.
4. **Find your own row** by a unique value your test created (an email with a random part, an order number), never "the latest row".

## 8. Practice: fifteen questions (30 min)

`practice.sql` holds fifteen queries, from a simple SELECT to three-table joins, a CASE and a subquery. Try to write each one yourself from its comment first, then run the file:

```bash
python query.py --file practice.sql
```

<details><summary>Expected results after <code>python seed_orders.py</code> on a fresh ShopEasy (selected)</summary>

```
sql> SELECT o.number, u.name, o.status, o.total FROM orders o JOIN users u ON u.id = o.user_id ORDER BY o.number
number   | name       | status    | total
---------+------------+-----------+-------
SE-10001 | Asha Rao   | Delivered | 1997.0
SE-10002 | Asha Rao   | Placed    | 8148.0
SE-10003 | Ravi Kumar | Placed    | 2094.0
SE-10004 | Ravi Kumar | Cancelled | 3648.0
SE-10005 | Meera Iyer | Delivered | 4395.0
SE-10006 | Meera Iyer | Placed    | 749.0

sql> SELECT number, subtotal, discount, total FROM orders WHERE coupon = 'FIRST10'
number   | subtotal | discount | total
---------+----------+----------+-------
SE-10001 | 2197.0   | 200.0    | 1997.0
SE-10005 | 4595.0   | 200.0    | 4395.0

sql> SELECT name FROM products WHERE id NOT IN (SELECT product_id FROM order_items) ORDER BY name
name
-----------------
Desk Lamp
USB-C Charger 65W
```

Read the FIRST10 rows as a tester: 10% of Rs 2,197 is Rs 219.70, but the discount is Rs 200. That is the cap from requirement REQ-CART-03 working, and SQL showed it in one line.

</details>

## 9. Hands-on lab: automated database checks (90 min)

The lab is in [industry-labs/m1-sql-database-testing](../../Real-Time-Project/industry-labs/m1-sql-database-testing/). Its `conftest.py` starts its own ShopEasy with its own database file, so the tests know exactly where the app writes and nothing else can change it:

```python
@pytest.fixture(scope="session")
def shop(request):
    server = AppServer(REAL_TIME_PROJECT / "shopeasy-app", bugs=request.config.getoption("--bugs-mode"),
                       latency_ms=0).start()
    yield server
    server.stop()


@pytest.fixture(scope="session")
def db(shop):
    """Read-only connection to the database file this ShopEasy writes to."""
    database = Db(shop.workdir / "shop.db")
    yield database
    database.close()
```

`db.py` is a ten-line helper with `all`, `one` and `scalar`, and opens the file with `mode=ro`.

### Part A: data-quality checks (30 min)

Each rule is a query that returns the rows **breaking** it. An empty result means the rule holds:

```python
RULES = {
    "every product has a positive price":
        "SELECT id, name, price FROM products WHERE price <= 0",
    "emails are unique, ignoring case":
        "SELECT LOWER(email) AS email, COUNT(*) AS n FROM users GROUP BY LOWER(email) HAVING COUNT(*) > 1",
    "every order item belongs to an existing order":
        "SELECT oi.order_id FROM order_items oi LEFT JOIN orders o ON o.id = oi.order_id WHERE o.id IS NULL",
    "total = subtotal - discount + delivery fee":
        "SELECT number, subtotal, discount, delivery_fee, total FROM orders "
        "WHERE ABS(total - (subtotal - discount + delivery_fee)) > 0.01",
    # ... eleven rules in tests/test_data_quality.py
}

@pytest.mark.parametrize("sql", RULES.values(), ids=RULES.keys())
def test_data_quality_rule(seeded_db, sql):
    broken = seeded_db.all(sql)
    assert broken == [], f"{len(broken)} row(s) break the rule: {broken[:5]}"
```

Two details that make these checks trustworthy:

- `seeded_db` first places six real orders through the API. A check that finds nothing in an **empty** table proves nothing, so `test_the_checks_ran_on_real_orders` asserts there was data.
- Money is compared with a tolerance (`> 0.01`), because prices are stored as decimals.

**Your task:** add two rules of your own: "no cart holds more of a product than its stock" and "a Final Sale item is never in a 'Return requested' order". (Answers are at the end of the lab.)

### Part B: API action, then database check (40 min)

```python
def test_cancelling_gives_the_stock_back(api, db, customer, new_product):
    pid = new_product["id"]                       # a product made for this test: stock 10
    api.post("/api/cart/items", headers=customer["headers"], data={"product_id": pid, "quantity": 4})
    number = api.post("/api/orders", headers=customer["headers"], data=ADDRESS | UPI).json()["number"]
    assert db.scalar("SELECT stock FROM products WHERE id = ?", (pid,)) == 6

    api.post(f"/api/orders/{number}/cancel", headers=customer["headers"])

    assert db.scalar("SELECT status FROM orders WHERE number = ?", (number,)) == "Cancelled"
    assert db.scalar("SELECT stock FROM products WHERE id = ?", (pid,)) == 10, "stock was not given back"
```

Read the other tests in `tests/test_api_writes_the_database.py`: each checks something the API alone cannot show.

| Test | What only the database shows |
| --- | --- |
| `test_register_stores_a_hashed_password` | the password is stored as a 64-character hash with a salt, never as text |
| `test_failed_logins_are_counted_and_lock_the_account` | the counter goes 1, 2, 3, 4, then `locked = 1` |
| `test_login_creates_a_session_and_logout_deletes_it` | logout really deletes the session row |
| `test_placing_an_order_writes_every_table_correctly` | the order row, its items, the stock and the emptied cart |
| `test_a_refused_order_changes_nothing` | a 422 leaves no half-written order (the transaction rolled back) |
| `test_deleting_a_product_leaves_no_orphans` | its reviews and cart lines are deleted too |
| `test_zero_price_product_is_refused_and_not_saved` | the refused product is really not in the table |

### Part C: browser action, then database check (10 min)

`tests/test_ui_writes_the_database.py` registers through the real form with Playwright, then checks there is exactly **one** user row with the right values: UI → API → database in one test.

### Part D: run it, then hunt bugs (10 min)

```bash
cd Real-Time-Project/industry-labs/m1-sql-database-testing
pytest                     # 22 passed
pytest --bugs-mode         # ShopEasy with its deliberate bugs
```

Expected with `--bugs-mode`: 3 failed, 19 passed:

```
FAILED tests/test_api_writes_the_database.py::test_cancelling_gives_the_stock_back
FAILED tests/test_api_writes_the_database.py::test_zero_price_product_is_refused_and_not_saved
FAILED tests/test_data_quality.py::test_data_quality_rule[every product has a positive price]
```

The database checks caught bug 4 (cancelling does not put stock back) and bug 6 (a zero-price product is accepted). Look at the third failure: the data-quality rule found the bad product that an earlier test let in. That is what data-quality checks are for: they find bad data no matter which path wrote it.

<details><summary>Answers to Part A's two extra rules</summary>

```python
"no cart holds more of a product than its stock":
    "SELECT ci.user_id, p.name, ci.quantity, p.stock FROM cart_items ci "
    "JOIN products p ON p.id = ci.product_id WHERE ci.quantity > p.stock",
"a Final Sale item is never in a 'Return requested' order":
    "SELECT o.number, oi.name FROM orders o JOIN order_items oi ON oi.order_id = o.id "
    "WHERE o.status = 'Return requested' AND oi.final_sale = 1",
```

Run `pytest --bugs-mode` after adding them: does the first rule catch bug 5 (quantity can exceed stock)? Only if a test leaves such a cart behind: think about which test you would add so it does.

</details>

## 10. Assignment (due before Day 37)

1. Write five more queries for questions a product owner might ask: best-selling product by quantity, revenue per payment method, customers who used FIRST10 twice (should be none), average order value per city, and orders placed today.
2. Add a database check to one test of your [Framework v1](../Phase-4-Advanced-Playwright-and-AI/Day-32-Framework-v1-Mini-Project-and-AI-Code-Review.md): a `db` fixture that is skipped (`pytest.skip`) when the framework runs against an external `BASE_URL`, where you have no database file.
3. Write one paragraph for your team wiki: "When we check the database in tests, and when we do not."

## 11. Quiz

<details><summary>1. What is the difference between a primary key and a foreign key?</summary>

A primary key identifies a row in its own table (unique, never repeated). A foreign key is a column that points to another table's primary key, which is how rows are linked (`orders.user_id` → `users.id`).

</details>

<details><summary>2. WHERE or HAVING for "categories with an average price above Rs 1,000"?</summary>

HAVING: `GROUP BY category HAVING AVG(price) > 1000`. The average only exists after grouping; WHERE filters single rows before grouping.

</details>

<details><summary>3. You need every customer, including customers with no orders. INNER JOIN or LEFT JOIN?</summary>

LEFT JOIN from users to orders. An INNER JOIN drops customers with no matching order.

</details>

<details><summary>4. Why does <code>WHERE delivered_at = NULL</code> return no rows?</summary>

NULL is "unknown", and comparing anything with unknown is never true. Use `WHERE delivered_at IS NULL`.

</details>

<details><summary>5. Why do the lab's tests use <code>?</code> placeholders instead of f-strings?</summary>

Placeholders send values separately from the SQL, so a value can never change the query (no SQL injection, no broken quotes in names like O'Brien). It is the habit to have in all code, tests included.

</details>

<details><summary>6. Why should tests create orders through the API instead of INSERTing rows?</summary>

The API applies the app's rules (stock, coupons, validation, transactions). Inserted rows can describe a situation the app could never create, so the test may pass or fail for reasons that never happen to a real user, and real bugs stay hidden.

</details>

<details><summary>7. A data-quality check returns no rows. Is the rule proven?</summary>

Only if there was data to check. An empty table also returns no rows. That is why the lab asserts that at least six orders with three different statuses exist.

</details>

## 12. Interview questions with model answers

<details><summary>1. How do you use SQL in testing?</summary>

To verify what the application stored after an action (order rows, stock, audit records, hashed passwords), to find broken data with data-quality queries (orphans, duplicates, totals that do not add up), to find test data ("a customer with a delivered order"), and to test migrations and ETL jobs by comparing source and target counts and values. I use a read-only user, parameterised queries, and I create data through the application, not by inserting it.

</details>

<details><summary>2. Write a query for the second-highest product price.</summary>

`SELECT MAX(price) FROM products WHERE price < (SELECT MAX(price) FROM products);` or `SELECT DISTINCT price FROM products ORDER BY price DESC LIMIT 1 OFFSET 1;`. Mention ties: DISTINCT makes the second form return the second distinct price.

</details>

<details><summary>3. How do you find duplicate emails?</summary>

`SELECT LOWER(email), COUNT(*) FROM users GROUP BY LOWER(email) HAVING COUNT(*) > 1;`. LOWER catches duplicates that differ only by case, which a unique constraint on the raw column does not prevent.

</details>

<details><summary>4. Explain INNER, LEFT, RIGHT and FULL joins.</summary>

INNER keeps only matching rows. LEFT keeps every row from the left table, with NULLs where the right has no match; RIGHT is the mirror. FULL keeps every row from both sides. For testers LEFT JOIN plus `IS NULL` is the tool for finding missing or orphaned records.

</details>

<details><summary>5. An API test passes but the data in the database is wrong. How do you prevent that in future?</summary>

Add database assertions to the tests for money-moving and state-changing calls, and run scheduled data-quality checks (totals, orphans, allowed statuses) on test environments and, read-only, on a production replica. Report the root cause: the API mapped or saved a field incorrectly, so add a contract or integration test at that layer too.

</details>

<details><summary>6. How do you test a data migration?</summary>

Compare source and target: row counts per table, sums of money columns, a sample of rows field by field, NULLs and defaults in new columns, foreign keys still valid (no orphans), and the application still works on the migrated data (smoke tests). Run it on a copy of production-sized data and time it.

</details>

## 13. Recap

1. A database is strict tables linked by keys; read the schema first.
2. SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY … LIMIT, in that order.
3. LEFT JOIN plus `IS NULL` finds missing and orphaned rows; NULL needs `IS NULL`.
4. Act through the API or UI, then check the database read-only, with `?` placeholders.
5. Data-quality checks return the rows breaking a rule, and must prove there was data to check.
