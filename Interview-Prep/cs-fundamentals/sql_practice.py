"""SQL interview questions for testers, runnable on SQLite (built into Python; nothing to install).

    python sql_practice.py            prints every question, its query and the result
    pytest test_sql_practice.py       checks every answer

Try each question yourself first: cover the SQL, write your own, then compare.
"""
import sqlite3

SCHEMA = """
CREATE TABLE users  (id INTEGER PRIMARY KEY, email TEXT, country TEXT, created_at TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), total REAL, status TEXT, created_at TEXT);
CREATE TABLE order_items (order_id INTEGER REFERENCES orders(id), sku TEXT, qty INTEGER, price REAL);
CREATE TABLE test_runs (test TEXT, run_id INTEGER, outcome TEXT, duration_ms INTEGER, started_at TEXT);
"""

DATA = """
INSERT INTO users VALUES (1,'asha@example.com','IN','2026-11-01'), (2,'ben@example.com','UK','2026-11-02'),
  (3,'ASHA@example.com','IN','2026-11-03'), (4,'chen@example.com','SG','2026-11-04'), (5,'dina@example.com','IN','2026-11-05');
INSERT INTO orders VALUES (10,1,59.98,'paid','2026-11-10'), (11,1,15.99,'paid','2026-11-12'), (12,2,120.00,'paid','2026-11-12'),
  (13,4,9.99,'cancelled','2026-11-13'), (14,2,45.00,'paid','2026-11-14'), (15,99,30.00,'paid','2026-11-15');
INSERT INTO order_items VALUES (10,'BACKPACK',2,29.99), (11,'TSHIRT',1,15.99), (12,'JACKET',2,49.99), (12,'CAP',1,20.02),
  (13,'ONESIE',1,9.99), (14,'LIGHT',3,15.00);
INSERT INTO test_runs VALUES
  ('test_login',1,'pass',1200,'2026-12-01 10:00'), ('test_login',2,'pass',1300,'2026-12-02 10:00'), ('test_login',3,'fail',5100,'2026-12-03 10:00'),
  ('test_cart',1,'pass',900,'2026-12-01 10:01'),  ('test_cart',2,'fail',950,'2026-12-02 10:01'),   ('test_cart',3,'fail',980,'2026-12-03 10:01'),
  ('test_pay',1,'pass',2100,'2026-12-01 10:02'),  ('test_pay',2,'pass',2050,'2026-12-02 10:02'),  ('test_pay',3,'pass',2200,'2026-12-03 10:02');
"""

# (question, query, what it teaches)
QUESTIONS = {
    "duplicate_emails": (
        "Find email addresses used by more than one user, ignoring case (a classic data-quality bug).",
        "SELECT LOWER(email) AS email, COUNT(*) AS n FROM users GROUP BY LOWER(email) HAVING COUNT(*) > 1",
        "GROUP BY + HAVING; normalise before comparing"),
    "users_without_orders": (
        "List users who never placed an order.",
        "SELECT u.id, u.email FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.id IS NULL ORDER BY u.id",
        "LEFT JOIN ... IS NULL (anti-join)"),
    "orphan_orders": (
        "Find orders whose user does not exist (broken referential integrity).",
        "SELECT o.id, o.user_id FROM orders o LEFT JOIN users u ON u.id = o.user_id WHERE u.id IS NULL",
        "Tests for data the application should never create"),
    "orders_per_user": (
        "How many paid orders does each user have, including users with zero?",
        "SELECT u.id, COUNT(o.id) AS paid_orders FROM users u "
        "LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'paid' GROUP BY u.id ORDER BY u.id",
        "Filter in the ON clause, not WHERE, or the zero rows disappear; COUNT(col) skips NULLs"),
    "second_highest_order": (
        "What is the second highest order total? (No result if there is none.)",
        "SELECT DISTINCT total FROM orders ORDER BY total DESC LIMIT 1 OFFSET 1",
        "DISTINCT handles ties; also know the DENSE_RANK version"),
    "totals_that_do_not_match_items": (
        "Find orders whose stored total differs from the sum of their items by more than one cent.",
        "SELECT o.id, o.total, ROUND(SUM(i.qty * i.price), 2) AS items_total FROM orders o "
        "JOIN order_items i ON i.order_id = o.id GROUP BY o.id, o.total "
        "HAVING ABS(o.total - SUM(i.qty * i.price)) > 0.01",
        "A reconciliation check: the kind of SQL testers write to find real bugs"),
    "failure_rate_per_test": (
        "Failure rate per test, highest first.",
        "SELECT test, ROUND(AVG(outcome = 'fail'), 2) AS failure_rate FROM test_runs GROUP BY test "
        "ORDER BY failure_rate DESC, test",
        "AVG over a boolean expression"),
    "latest_run_per_test": (
        "The latest outcome of each test.",
        "SELECT test, outcome FROM (SELECT test, outcome, ROW_NUMBER() OVER "
        "(PARTITION BY test ORDER BY started_at DESC) AS rn FROM test_runs) WHERE rn = 1 ORDER BY test",
        "Window function ROW_NUMBER for 'latest per group'"),
    "newly_broken_tests": (
        "Tests that passed in run 2 but failed in run 3.",
        "SELECT a.test FROM test_runs a JOIN test_runs b ON a.test = b.test "
        "WHERE a.run_id = 2 AND a.outcome = 'pass' AND b.run_id = 3 AND b.outcome = 'fail'",
        "Self-join to compare rows of the same table"),
    "duration_jump": (
        "Runs at least twice as slow as the same test's previous run.",
        "SELECT test, run_id, duration_ms, prev FROM (SELECT test, run_id, duration_ms, "
        "LAG(duration_ms) OVER (PARTITION BY test ORDER BY run_id) AS prev FROM test_runs) "
        "WHERE prev IS NOT NULL AND duration_ms >= 2 * prev",
        "LAG for performance regressions"),
    "running_revenue": (
        "Running total of paid revenue by day.",
        "SELECT created_at, SUM(total) AS day_total, SUM(SUM(total)) OVER (ORDER BY created_at) AS running "
        "FROM orders WHERE status = 'paid' GROUP BY created_at ORDER BY created_at",
        "Aggregate inside a window function"),
}


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA + DATA)
    return db


def answer(name: str, db: sqlite3.Connection | None = None) -> list[tuple]:
    db = db or connect()
    return db.execute(QUESTIONS[name][1]).fetchall()


if __name__ == "__main__":
    db = connect()
    for name, (question, sql, lesson) in QUESTIONS.items():
        print(f"\n{question}\n  SQL:    {sql}\n  Result: {answer(name, db)}\n  Lesson: {lesson}")
