"""SQLite database: schema, seed data and reset. One file, no server to install."""
import hashlib
import os
import sqlite3
from contextlib import contextmanager

from shopeasy_app import settings

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
    password_hash TEXT NOT NULL, salt TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'customer',
    failed_logins INTEGER NOT NULL DEFAULT 0, locked INTEGER NOT NULL DEFAULT 0, avatar TEXT
);
CREATE TABLE sessions (token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires_at TEXT NOT NULL);
CREATE TABLE products (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price REAL NOT NULL,
    stock INTEGER NOT NULL, description TEXT NOT NULL, final_sale INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
    rating INTEGER NOT NULL, comment TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE cart_items (
    user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL,
    PRIMARY KEY (user_id, product_id)
);
CREATE TABLE carts (user_id INTEGER PRIMARY KEY, coupon TEXT, delivery TEXT NOT NULL DEFAULT 'standard');
CREATE TABLE orders (
    id INTEGER PRIMARY KEY, number TEXT UNIQUE NOT NULL, user_id INTEGER NOT NULL, status TEXT NOT NULL,
    subtotal REAL NOT NULL, discount REAL NOT NULL, delivery_fee REAL NOT NULL, total REAL NOT NULL,
    coupon TEXT, delivery TEXT NOT NULL, payment_method TEXT NOT NULL,
    full_name TEXT NOT NULL, phone TEXT NOT NULL, address TEXT NOT NULL, city TEXT NOT NULL,
    state TEXT NOT NULL, pin TEXT NOT NULL,
    created_at TEXT NOT NULL, delivered_at TEXT
);
CREATE TABLE order_items (
    order_id INTEGER NOT NULL, product_id INTEGER NOT NULL, name TEXT NOT NULL,
    price REAL NOT NULL, quantity INTEGER NOT NULL, final_sale INTEGER NOT NULL
);
"""

USERS = [  # email, name, password, role, locked
    ("asha@shopeasy.test", "Asha Rao", "Passw0rd!", "customer", 0),
    ("ravi@shopeasy.test", "Ravi Kumar", "Passw0rd!", "customer", 0),
    ("meera@shopeasy.test", "Meera Iyer", "Passw0rd!", "customer", 0),
    ("locked@shopeasy.test", "Lata Locked", "Passw0rd!", "customer", 1),
    ("admin@shopeasy.test", "Store Admin", "Admin@123", "admin", 0),
]

PRODUCTS = [  # name, category, price (Rs, GST included), stock, description, final_sale
    ("Wireless Mouse", "Electronics", 799, 25, "Silent clicks, 18-month battery life.", 0),
    ("Mechanical Keyboard", "Electronics", 3499, 10, "Hot-swappable switches with white backlight.", 0),
    ("Noise Cancelling Headphones", "Electronics", 7999, 5, "40 hours of playback, fast charging.", 0),
    ("USB-C Charger 65W", "Electronics", 1499, 0, "Charges a laptop and a phone at once.", 0),
    ("Clean Code", "Books", 599, 40, "A handbook of agile software craftsmanship.", 0),
    ("Lessons Learned in Software Testing", "Books", 899, 15, "200 short lessons from experienced testers.", 0),
    ("The Pragmatic Programmer", "Books", 749, 3, "From journeyman to master.", 1),
    ("Steel Water Bottle", "Home", 449, 60, "Keeps drinks cold for 24 hours.", 0),
    ("Ceramic Coffee Mug", "Home", 299, 80, "350 ml, microwave safe.", 0),
    ("Desk Lamp", "Home", 1299, 12, "Three colour temperatures, USB powered.", 1),
    ("Cotton T-Shirt", "Clothing", 499, 100, "100% cotton, regular fit.", 0),
    ("Rain Jacket", "Clothing", 2199, 8, "Waterproof, packs into its own pocket.", 0),
]


def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def transaction():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def reset() -> None:
    """Drop everything and load the seed data again (used at start-up and by /api/test/reset)."""
    with transaction() as conn:
        tables = [r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for table in tables:
            conn.execute(f"DROP TABLE IF EXISTS {table}")
        conn.executescript(SCHEMA)
        for email, name, password, role, locked in USERS:
            salt = os.urandom(8).hex()
            conn.execute("INSERT INTO users (email, name, password_hash, salt, role, locked) VALUES (?,?,?,?,?,?)",
                         (email, name, hash_password(password, salt), salt, role, locked))
        conn.executemany("INSERT INTO products (name, category, price, stock, description, final_sale) "
                         "VALUES (?,?,?,?,?,?)", PRODUCTS)
        conn.executemany("INSERT INTO reviews (product_id, user_id, rating, comment, created_at) VALUES (?,?,?,?,?)", [
            (1, 2, 5, "Works perfectly with my laptop.", "2026-11-02T10:00:00"),
            (1, 3, 4, "Good mouse, a bit small for big hands.", "2026-11-20T18:30:00"),
            (5, 1, 5, "Every tester should read this.", "2026-10-11T09:15:00"),
        ])


def init() -> None:
    if not settings.DB_PATH.exists():
        reset()
