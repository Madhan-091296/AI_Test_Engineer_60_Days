"""Part 2: do an action through the API, then check the database row by row.
The API answer can look right while the data underneath is wrong: these tests look underneath."""
from conftest import ADDRESS, PASSWORD, UPI


def user_row(db, email):
    return db.one("SELECT * FROM users WHERE email = ?", (email,))     # ALWAYS ? placeholders, never f-strings


def test_register_stores_a_hashed_password(db, customer):
    row = user_row(db, customer["email"])
    assert row["name"] == "Db Tester" and row["role"] == "customer"
    assert row["password_hash"] != PASSWORD and len(row["password_hash"]) == 64     # sha-256 hex
    assert row["salt"] and row["failed_logins"] == 0 and row["locked"] == 0


def test_failed_logins_are_counted_and_lock_the_account(api, db, customer):
    for attempt in range(1, 6):
        api.post("/api/auth/login", data={"email": customer["email"], "password": "wrong"})
        if attempt < 5:
            assert user_row(db, customer["email"])["failed_logins"] == attempt
    assert user_row(db, customer["email"])["locked"] == 1


def test_login_creates_a_session_and_logout_deletes_it(api, db, customer):
    assert db.scalar("SELECT COUNT(*) FROM sessions WHERE token = ?", (customer["token"],)) == 1
    api.post("/api/auth/logout", headers=customer["headers"])
    assert db.scalar("SELECT COUNT(*) FROM sessions WHERE token = ?", (customer["token"],)) == 0


def test_placing_an_order_writes_every_table_correctly(api, db, customer, new_product):
    pid = new_product["id"]
    api.post("/api/cart/items", headers=customer["headers"], data={"product_id": pid, "quantity": 3})
    assert db.scalar("SELECT quantity FROM cart_items ci JOIN users u ON u.id = ci.user_id "
                     "WHERE u.email = ? AND ci.product_id = ?", (customer["email"], pid)) == 3

    order = api.post("/api/orders", headers=customer["headers"], data=ADDRESS | UPI).json()

    row = db.one("SELECT o.*, u.email FROM orders o JOIN users u ON u.id = o.user_id WHERE o.number = ?",
                 (order["number"],))
    assert row["email"] == customer["email"]                             # saved for the right customer
    assert row["status"] == "Placed" and row["payment_method"] == "upi" and row["pin"] == "560001"
    assert (row["subtotal"], row["total"]) == (1500.0, order["total"])   # 3 x Rs 500; DB agrees with the API
    items = db.all("SELECT product_id, quantity, price FROM order_items WHERE order_id = ?", (row["id"],))
    assert items == [{"product_id": pid, "quantity": 3, "price": 500.0}]
    assert db.scalar("SELECT stock FROM products WHERE id = ?", (pid,)) == 7          # 10 - 3
    assert db.scalar("SELECT COUNT(*) FROM cart_items WHERE user_id = ?", (row["user_id"],)) == 0   # cart emptied


def test_cancelling_gives_the_stock_back(api, db, customer, new_product):
    pid = new_product["id"]
    api.post("/api/cart/items", headers=customer["headers"], data={"product_id": pid, "quantity": 4})
    number = api.post("/api/orders", headers=customer["headers"], data=ADDRESS | UPI).json()["number"]
    assert db.scalar("SELECT stock FROM products WHERE id = ?", (pid,)) == 6

    api.post(f"/api/orders/{number}/cancel", headers=customer["headers"])

    assert db.scalar("SELECT status FROM orders WHERE number = ?", (number,)) == "Cancelled"
    assert db.scalar("SELECT stock FROM products WHERE id = ?", (pid,)) == 10, "stock was not given back"


def test_a_refused_order_changes_nothing(api, db, customer, new_product):
    """A failed request must leave no half-written data (the transaction is rolled back)."""
    orders_before = db.scalar("SELECT COUNT(*) FROM orders")
    api.post("/api/cart/items", headers=customer["headers"], data={"product_id": new_product["id"], "quantity": 2})
    response = api.post("/api/orders", headers=customer["headers"], data=ADDRESS | UPI | {"pin": "012345"})
    assert response.status == 422
    assert db.scalar("SELECT COUNT(*) FROM orders") == orders_before
    assert db.scalar("SELECT stock FROM products WHERE id = ?", (new_product["id"],)) == 10
    assert db.scalar("SELECT COUNT(*) FROM cart_items ci JOIN users u ON u.id = ci.user_id WHERE u.email = ?",
                     (customer["email"],)) == 1                           # the cart is still there


def test_deleting_a_product_leaves_no_orphans(api, db, admin_token, customer):
    headers = {"Authorization": f"Bearer {admin_token}"}
    product = api.post("/api/products", headers=headers, data={
        "name": "To Be Deleted", "category": "Home", "price": 100.0, "stock": 5,
        "description": "Deleted by the test.", "final_sale": False}).json()
    api.post(f"/api/products/{product['id']}/reviews", headers=customer["headers"],
             data={"rating": 4, "comment": "Fine."})
    api.post("/api/cart/items", headers=customer["headers"], data={"product_id": product["id"], "quantity": 1})

    api.delete(f"/api/products/{product['id']}", headers=headers)

    for table in ("products WHERE id", "reviews WHERE product_id", "cart_items WHERE product_id"):
        assert db.scalar(f"SELECT COUNT(*) FROM {table} = ?", (product["id"],)) == 0, table


def test_zero_price_product_is_refused_and_not_saved(api, db, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = api.post("/api/products", headers=headers, data={
        "name": "Free Lunch", "category": "Home", "price": 0, "stock": 5, "description": "x", "final_sale": False})
    assert response.status == 422
    assert db.scalar("SELECT COUNT(*) FROM products WHERE name = 'Free Lunch'") == 0
