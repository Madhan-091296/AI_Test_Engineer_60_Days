"""Part 1: data-quality checks. Pure SQL: each query looks for rows that must NOT exist.
An empty result means the rule holds. These checks run the same way on a test database or
(read-only) on a copy of production data."""
import pytest

# rule -> a query that returns the rows breaking it
RULES = {
    "every product has a positive price":
        "SELECT id, name, price FROM products WHERE price <= 0",
    "no product has negative stock":
        "SELECT id, name, stock FROM products WHERE stock < 0",
    "emails are unique, ignoring case":
        "SELECT LOWER(email) AS email, COUNT(*) AS n FROM users GROUP BY LOWER(email) HAVING COUNT(*) > 1",
    "passwords are never stored in plain text":
        "SELECT id, email FROM users WHERE password_hash = 'Passw0rd!' OR LENGTH(password_hash) < 64",
    "ratings are between 1 and 5":
        "SELECT id, rating FROM reviews WHERE rating NOT BETWEEN 1 AND 5",
    "every review belongs to an existing product and user":
        "SELECT r.id FROM reviews r LEFT JOIN products p ON p.id = r.product_id "
        "LEFT JOIN users u ON u.id = r.user_id WHERE p.id IS NULL OR u.id IS NULL",
    "every order item belongs to an existing order":
        "SELECT oi.order_id FROM order_items oi LEFT JOIN orders o ON o.id = oi.order_id WHERE o.id IS NULL",
    "order statuses are only the allowed ones":
        "SELECT number, status FROM orders WHERE status NOT IN "
        "('Placed', 'Shipped', 'Delivered', 'Cancelled', 'Return requested')",
    "only delivered (or returned) orders have a delivery date":
        "SELECT number, status, delivered_at FROM orders WHERE delivered_at IS NOT NULL "
        "AND status NOT IN ('Delivered', 'Return requested')",
    "total = subtotal - discount + delivery fee":
        "SELECT number, subtotal, discount, delivery_fee, total FROM orders "
        "WHERE ABS(total - (subtotal - discount + delivery_fee)) > 0.01",
    "the subtotal equals the sum of the order's items":
        "SELECT o.number, o.subtotal, SUM(oi.price * oi.quantity) AS items_total FROM orders o "
        "JOIN order_items oi ON oi.order_id = o.id GROUP BY o.id HAVING ABS(o.subtotal - items_total) > 0.01",
}


@pytest.mark.parametrize("sql", RULES.values(), ids=RULES.keys())
def test_data_quality_rule(seeded_db, sql):
    broken = seeded_db.all(sql)
    assert broken == [], f"{len(broken)} row(s) break the rule: {broken[:5]}"


def test_the_checks_ran_on_real_orders(seeded_db):
    """A check that finds nothing in an EMPTY table proves nothing: make sure there was data."""
    assert seeded_db.scalar("SELECT COUNT(*) FROM orders") >= 6
    assert seeded_db.scalar("SELECT COUNT(DISTINCT status) FROM orders") >= 3


def test_seed_data_is_what_the_requirements_say(db):
    assert db.scalar("SELECT COUNT(*) FROM products") >= 12
    assert db.scalar("SELECT stock FROM products WHERE name = 'USB-C Charger 65W'") == 0      # the out-of-stock item
    assert db.scalar("SELECT locked FROM users WHERE email = 'locked@shopeasy.test'") == 1
    assert db.scalar("SELECT role FROM users WHERE email = 'admin@shopeasy.test'") == "admin"
