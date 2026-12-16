"""ShopEasy business rules. The rules are written down in docs/requirements.md; every rule raises an
AppError with a status code, an error code, a message and (for forms) the field that is wrong."""
import csv
import io
import os
import re
import secrets
from datetime import datetime, timedelta, timezone

from shopeasy_app import db, settings

CATEGORIES = ["Electronics", "Books", "Home", "Clothing"]
STATES = ["Andhra Pradesh", "Delhi", "Gujarat", "Karnataka", "Kerala", "Maharashtra", "Tamil Nadu",
          "Telangana", "Uttar Pradesh", "West Bengal"]
BANKS = ["HDFC Bank", "ICICI Bank", "State Bank of India", "Axis Bank"]
PAGE_SIZE = 8
EXPRESS_FEE = 149
COD_LIMIT = 5000
FIRST10_RATE, FIRST10_CAP = 0.10, 200
RETURN_DAYS = 14
MAX_QTY = 10


class AppError(Exception):
    def __init__(self, status: int, code: str, message: str, field: str | None = None):
        super().__init__(message)
        self.status, self.code, self.message, self.field = status, code, message, field

    def to_dict(self) -> dict:
        error = {"code": self.code, "message": self.message}
        if self.field:
            error["field"] = self.field
        return {"error": error}


def now() -> datetime:
    return datetime.now(timezone.utc)


def money(value: float) -> float:
    return round(value + 1e-9, 2)


# ---------------------------------------------------------------- accounts
EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


def register(name: str, email: str, password: str) -> dict:
    name, email = (name or "").strip(), (email or "").strip().lower()
    if not 2 <= len(name) <= 60:
        raise AppError(422, "invalid_name", "Name must be 2 to 60 characters.", "name")
    if not EMAIL_RE.match(email):
        raise AppError(422, "invalid_email", "Enter a valid email address.", "email")
    if len(password or "") < 8 or not re.search(r"\d", password) or not re.search(r"[A-Za-z]", password) \
            or not re.search(r"[^\w\s]", password):
        raise AppError(422, "weak_password",
                       "Password needs at least 8 characters, with a letter, a number and a symbol.", "password")
    with db.transaction() as conn:
        if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            raise AppError(409, "email_taken", "An account with this email already exists.", "email")
        salt = os.urandom(8).hex()
        cur = conn.execute("INSERT INTO users (email, name, password_hash, salt) VALUES (?,?,?,?)",
                           (email, name, db.hash_password(password, salt), salt))
        return {"id": cur.lastrowid, "email": email, "name": name, "role": "customer"}


def login(email: str, password: str) -> dict:
    email = (email or "").strip().lower()
    with db.transaction() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and user["locked"]:
            raise AppError(423, "account_locked", "Your account is locked. Contact support.")
        wrong = not user or db.hash_password(password or "", user["salt"]) != user["password_hash"]
        if wrong and user:                     # count the failure; committed before the error is raised
            failed = user["failed_logins"] + 1
            conn.execute("UPDATE users SET failed_logins = ?, locked = ? WHERE id = ?",
                         (failed, int(failed >= settings.MAX_FAILED_LOGINS), user["id"]))
    if wrong:
        raise AppError(401, "invalid_credentials", "Email or password is incorrect.")
    with db.transaction() as conn:
        conn.execute("UPDATE users SET failed_logins = 0 WHERE id = ?", (user["id"],))
        token = secrets.token_urlsafe(24)
        expires = now() + timedelta(hours=settings.SESSION_HOURS)
        conn.execute("INSERT INTO sessions VALUES (?,?,?)", (token, user["id"], expires.isoformat()))
        return {"token": token, "expires_at": expires.isoformat(), "user": public_user(user)}


def logout(token: str) -> None:
    with db.transaction() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))


def user_for_token(token: str | None):
    if not token:
        return None
    with db.transaction() as conn:
        row = conn.execute("SELECT u.* , s.expires_at FROM sessions s JOIN users u ON u.id = s.user_id "
                           "WHERE s.token = ?", (token,)).fetchone()
    if not row or datetime.fromisoformat(row["expires_at"]) < now():
        return None
    return row


def public_user(user) -> dict:
    return {"id": user["id"], "email": user["email"], "name": user["name"], "role": user["role"],
            "avatar": user["avatar"]}


def save_avatar(user, filename: str, content_type: str, data: bytes) -> str:
    if content_type not in ("image/png", "image/jpeg"):
        raise AppError(422, "invalid_file_type", "Upload a PNG or JPG image.", "avatar")
    if len(data) > 1024 * 1024:
        raise AppError(413, "file_too_large", "The image must be 1 MB or smaller.", "avatar")
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    name = f"user{user['id']}{'.png' if content_type == 'image/png' else '.jpg'}"
    (settings.UPLOAD_DIR / name).write_bytes(data)
    with db.transaction() as conn:
        conn.execute("UPDATE users SET avatar = ? WHERE id = ?", (name, user["id"]))
    return name


# ---------------------------------------------------------------- products and reviews
def product_dict(row) -> dict:
    return {"id": row["id"], "name": row["name"], "category": row["category"], "price": row["price"],
            "stock": row["stock"], "in_stock": row["stock"] > 0, "description": row["description"],
            "final_sale": bool(row["final_sale"])}


def list_products(q: str = "", category: str = "", sort: str = "name_asc", page: int = 1) -> dict:
    sql, args = "SELECT * FROM products WHERE 1=1", []
    if q:
        if settings.BUGS:                                   # BUG 3: search is case-sensitive
            sql += " AND instr(name, ?) > 0"
        else:
            sql += " AND instr(lower(name), lower(?)) > 0"
        args.append(q.strip())
    if category:
        if category not in CATEGORIES:
            raise AppError(422, "invalid_category", f"Category must be one of {', '.join(CATEGORIES)}.", "category")
        sql += " AND category = ?"
        args.append(category)
    order = {"name_asc": "name ASC", "name_desc": "name DESC", "price_asc": "price ASC, name ASC",
             "price_desc": "price DESC, name ASC"}.get(sort)
    if not order:
        raise AppError(422, "invalid_sort", "Sort must be name_asc, name_desc, price_asc or price_desc.", "sort")
    if page < 1:
        raise AppError(422, "invalid_page", "Page must be 1 or more.", "page")
    with db.transaction() as conn:
        rows = conn.execute(f"{sql} ORDER BY {order}", args).fetchall()
    total = len(rows)
    start = (page - 1) * PAGE_SIZE
    return {"items": [product_dict(r) for r in rows[start:start + PAGE_SIZE]], "total": total,
            "page": page, "pages": max(1, -(-total // PAGE_SIZE)), "page_size": PAGE_SIZE}


def get_product(product_id: int) -> dict:
    with db.transaction() as conn:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if not row:
            raise AppError(404, "product_not_found", "Product not found.")
        reviews = conn.execute("SELECT r.rating, r.comment, r.created_at, u.name AS author FROM reviews r "
                               "JOIN users u ON u.id = r.user_id WHERE product_id = ? ORDER BY r.id",
                               (product_id,)).fetchall()
    product = product_dict(row)
    product["reviews"] = [dict(r) for r in reviews]
    product["rating"] = round(sum(r["rating"] for r in reviews) / len(reviews), 1) if reviews else None
    return product


def validate_product(data: dict, partial: bool = False) -> dict:
    clean = {}
    if "name" in data or not partial:
        name = str(data.get("name") or "").strip()
        if not 2 <= len(name) <= 80:
            raise AppError(422, "invalid_name", "Name must be 2 to 80 characters.", "name")
        clean["name"] = name
    if "category" in data or not partial:
        if data.get("category") not in CATEGORIES:
            raise AppError(422, "invalid_category", f"Category must be one of {', '.join(CATEGORIES)}.", "category")
        clean["category"] = data["category"]
    if "price" in data or not partial:
        price = data.get("price")
        if not isinstance(price, (int, float)) or isinstance(price, bool) or (price <= 0 and not settings.BUGS):
            raise AppError(422, "invalid_price", "Price must be a number greater than 0.", "price")  # BUG 6 above
        clean["price"] = float(price)
    if "stock" in data or not partial:
        stock = data.get("stock")
        if not isinstance(stock, int) or isinstance(stock, bool) or stock < 0:
            raise AppError(422, "invalid_stock", "Stock must be a whole number, 0 or more.", "stock")
        clean["stock"] = stock
    if "description" in data or not partial:
        clean["description"] = str(data.get("description") or "").strip()[:500]
    if "final_sale" in data or not partial:
        clean["final_sale"] = int(bool(data.get("final_sale", False)))
    return clean


def create_product(data: dict) -> dict:
    clean = validate_product(data)
    with db.transaction() as conn:
        cur = conn.execute("INSERT INTO products (name, category, price, stock, description, final_sale) "
                           "VALUES (:name, :category, :price, :stock, :description, :final_sale)", clean)
    return get_product(cur.lastrowid)


def update_product(product_id: int, data: dict, partial: bool) -> dict:
    get_product(product_id)
    clean = validate_product(data, partial)
    if clean:
        sets = ", ".join(f"{k} = :{k}" for k in clean)
        with db.transaction() as conn:
            conn.execute(f"UPDATE products SET {sets} WHERE id = :id", {**clean, "id": product_id})
    return get_product(product_id)


def delete_product(product_id: int) -> None:
    get_product(product_id)
    with db.transaction() as conn:
        conn.execute("DELETE FROM cart_items WHERE product_id = ?", (product_id,))
        conn.execute("DELETE FROM reviews WHERE product_id = ?", (product_id,))
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))


def add_review(user, product_id: int, rating, comment: str) -> dict:
    get_product(product_id)
    if not isinstance(rating, int) or isinstance(rating, bool) or not 1 <= rating <= 5:
        raise AppError(422, "invalid_rating", "Rating must be a whole number from 1 to 5.", "rating")
    comment = (comment or "").strip()
    if not 3 <= len(comment) <= 500:
        raise AppError(422, "invalid_comment", "Comment must be 3 to 500 characters.", "comment")
    with db.transaction() as conn:
        if conn.execute("SELECT 1 FROM reviews WHERE product_id = ? AND user_id = ?",
                        (product_id, user["id"])).fetchone():
            raise AppError(409, "already_reviewed", "You have already reviewed this product.")
        conn.execute("INSERT INTO reviews (product_id, user_id, rating, comment, created_at) VALUES (?,?,?,?,?)",
                     (product_id, user["id"], rating, comment, now().isoformat(timespec="seconds")))
    return get_product(product_id)


# ---------------------------------------------------------------- cart
def has_orders(conn, user_id: int) -> bool:
    return conn.execute("SELECT 1 FROM orders WHERE user_id = ? AND status != 'Cancelled'",
                        (user_id,)).fetchone() is not None


def get_cart(user) -> dict:
    with db.transaction() as conn:
        rows = conn.execute("SELECT p.id, p.name, p.price, p.stock, p.final_sale, c.quantity FROM cart_items c "
                            "JOIN products p ON p.id = c.product_id WHERE c.user_id = ? ORDER BY p.name",
                            (user["id"],)).fetchall()
        cart = conn.execute("SELECT * FROM carts WHERE user_id = ?", (user["id"],)).fetchone()
    coupon = cart["coupon"] if cart else None
    delivery = cart["delivery"] if cart else "standard"
    items = [{"product_id": r["id"], "name": r["name"], "price": r["price"], "quantity": r["quantity"],
              "stock": r["stock"], "final_sale": bool(r["final_sale"]),
              "line_total": money(r["price"] * r["quantity"])} for r in rows]
    subtotal = money(sum(i["line_total"] for i in items))
    discount = 0.0
    if coupon == "FIRST10":
        discount = money(subtotal * FIRST10_RATE)
        if not settings.BUGS:                               # BUG 1: no Rs 200 cap
            discount = min(discount, FIRST10_CAP)
    delivery_fee = EXPRESS_FEE if delivery == "express" and items else 0
    return {"items": items, "item_count": sum(i["quantity"] for i in items), "subtotal": subtotal,
            "coupon": coupon, "discount": discount, "delivery": delivery, "delivery_fee": float(delivery_fee),
            "total": money(subtotal - discount + delivery_fee), "cod_available": subtotal - discount + delivery_fee < COD_LIMIT}


def _check_quantity(quantity, stock: int) -> None:
    if not isinstance(quantity, int) or isinstance(quantity, bool) or not 1 <= quantity <= MAX_QTY:
        raise AppError(422, "invalid_quantity", f"Quantity must be from 1 to {MAX_QTY}.", "quantity")
    if stock == 0:
        raise AppError(409, "out_of_stock", "This product is out of stock.")
    if quantity > stock and not settings.BUGS:              # BUG 5: quantity can exceed stock
        raise AppError(409, "not_enough_stock", f"Only {stock} left in stock.", "quantity")


def add_to_cart(user, product_id: int, quantity=1) -> dict:
    product = get_product(product_id)
    with db.transaction() as conn:
        row = conn.execute("SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
                           (user["id"], product_id)).fetchone()
        new_qty = (row["quantity"] if row else 0) + (quantity if isinstance(quantity, int) else 0)
        _check_quantity(quantity, product["stock"])
        _check_quantity(new_qty, product["stock"])
        conn.execute("INSERT INTO cart_items VALUES (?,?,?) ON CONFLICT(user_id, product_id) "
                     "DO UPDATE SET quantity = excluded.quantity", (user["id"], product_id, new_qty))
    return get_cart(user)


def set_quantity(user, product_id: int, quantity) -> dict:
    product = get_product(product_id)
    _check_quantity(quantity, product["stock"])
    with db.transaction() as conn:
        cur = conn.execute("UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?",
                           (quantity, user["id"], product_id))
        if cur.rowcount == 0:
            raise AppError(404, "not_in_cart", "This product is not in your cart.")
    return get_cart(user)


def remove_from_cart(user, product_id: int) -> dict:
    with db.transaction() as conn:
        cur = conn.execute("DELETE FROM cart_items WHERE user_id = ? AND product_id = ?", (user["id"], product_id))
        if cur.rowcount == 0:
            raise AppError(404, "not_in_cart", "This product is not in your cart.")
    return get_cart(user)


def _ensure_cart_row(conn, user_id: int) -> None:
    conn.execute("INSERT OR IGNORE INTO carts (user_id) VALUES (?)", (user_id,))


def apply_coupon(user, code: str) -> dict:
    code = (code or "").strip().upper()
    if code != "FIRST10":
        raise AppError(404, "coupon_not_found", "This coupon code does not exist.", "coupon")
    with db.transaction() as conn:
        if has_orders(conn, user["id"]):
            raise AppError(422, "coupon_not_eligible", "FIRST10 is only for your first order.", "coupon")
        _ensure_cart_row(conn, user["id"])
        conn.execute("UPDATE carts SET coupon = ? WHERE user_id = ?", (code, user["id"]))
    return get_cart(user)


def remove_coupon(user) -> dict:
    with db.transaction() as conn:
        conn.execute("UPDATE carts SET coupon = NULL WHERE user_id = ?", (user["id"],))
    return get_cart(user)


def set_delivery(user, delivery: str) -> dict:
    if delivery not in ("standard", "express"):
        raise AppError(422, "invalid_delivery", "Delivery must be standard or express.", "delivery")
    with db.transaction() as conn:
        _ensure_cart_row(conn, user["id"])
        conn.execute("UPDATE carts SET delivery = ? WHERE user_id = ?", (delivery, user["id"]))
    return get_cart(user)


# ---------------------------------------------------------------- checkout and orders
def luhn_ok(number: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
    return total % 10 == 0


def validate_checkout(data: dict, total: float) -> dict:
    def text(field):
        return str(data.get(field) or "").strip()
    checks = [
        ("full_name", re.fullmatch(r"[A-Za-z][A-Za-z .'-]{1,59}", text("full_name")), "Enter your full name (letters only)."),
        ("phone", re.fullmatch(r"[6-9]\d{9}", text("phone")), "Enter a 10-digit mobile number starting with 6, 7, 8 or 9."),
        ("address", 5 <= len(text("address")) <= 200, "Address must be 5 to 200 characters."),
        ("city", re.fullmatch(r"[A-Za-z .-]{2,50}", text("city")), "Enter a valid city."),
        ("state", text("state") in STATES, "Choose a state."),
        ("pin", re.fullmatch(r"[1-9]\d{5}", text("pin")), "PIN code must be 6 digits and cannot start with 0."),
    ]
    for field, ok, message in checks:
        if not ok:
            raise AppError(422, f"invalid_{field}", message, field)
    method = text("payment_method")
    if method == "upi":
        if not re.fullmatch(r"[\w.-]{2,}@[A-Za-z]{2,}", text("upi_id")):
            raise AppError(422, "invalid_upi_id", "Enter a valid UPI ID, for example name@okbank.", "upi_id")
    elif method == "card":
        number = text("card_number").replace(" ", "")
        if not re.fullmatch(r"\d{16}", number) or not luhn_ok(number):
            raise AppError(422, "invalid_card_number", "Card number is not valid.", "card_number")
        match = re.fullmatch(r"(0[1-9]|1[0-2])/(\d{2})", text("card_expiry"))
        if not match:
            raise AppError(422, "invalid_card_expiry", "Expiry must be MM/YY.", "card_expiry")
        month, year = int(match.group(1)), 2000 + int(match.group(2))
        today = now()
        if (year, month) < (today.year, today.month):
            raise AppError(422, "card_expired", "This card has expired.", "card_expiry")
        if not re.fullmatch(r"\d{3}", text("card_cvv")):
            raise AppError(422, "invalid_card_cvv", "CVV must be 3 digits.", "card_cvv")
    elif method == "netbanking":
        if text("bank") not in BANKS:
            raise AppError(422, "invalid_bank", "Choose your bank.", "bank")
    elif method == "cod":
        if total >= COD_LIMIT and not settings.BUGS:        # BUG 2: COD allowed for any total
            raise AppError(422, "cod_not_available", "Cash on delivery is only for orders under Rs 5,000.",
                           "payment_method")
    else:
        raise AppError(422, "invalid_payment_method", "Choose a payment method.", "payment_method")
    return {k: text(k) for k in ("full_name", "phone", "address", "city", "state", "pin")} | {"payment_method": method}


def place_order(user, data: dict) -> dict:
    cart = get_cart(user)
    if not cart["items"]:
        raise AppError(422, "cart_empty", "Your cart is empty.")
    details = validate_checkout(data, cart["total"])
    with db.transaction() as conn:
        for item in cart["items"]:
            stock = conn.execute("SELECT stock FROM products WHERE id = ?", (item["product_id"],)).fetchone()["stock"]
            if item["quantity"] > stock and not settings.BUGS:
                raise AppError(409, "not_enough_stock", f"Only {stock} of {item['name']} left in stock.")
        if cart["coupon"] and has_orders(conn, user["id"]):
            raise AppError(422, "coupon_not_eligible", "FIRST10 is only for your first order.", "coupon")
        cur = conn.execute(
            "INSERT INTO orders (number, user_id, status, subtotal, discount, delivery_fee, total, coupon, delivery, "
            "payment_method, full_name, phone, address, city, state, pin, created_at) "
            "VALUES ('pending', ?, 'Placed', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user["id"], cart["subtotal"], cart["discount"], cart["delivery_fee"], cart["total"], cart["coupon"],
             cart["delivery"], details["payment_method"], details["full_name"], details["phone"], details["address"],
             details["city"], details["state"], details["pin"], now().isoformat(timespec="seconds")))
        order_id = cur.lastrowid
        number = f"SE-{10000 + order_id}"
        conn.execute("UPDATE orders SET number = ? WHERE id = ?", (number, order_id))
        for item in cart["items"]:
            conn.execute("INSERT INTO order_items VALUES (?,?,?,?,?,?)", (order_id, item["product_id"], item["name"],
                         item["price"], item["quantity"], int(item["final_sale"])))
            conn.execute("UPDATE products SET stock = MAX(stock - ?, 0) WHERE id = ?",
                         (item["quantity"], item["product_id"]))
        conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user["id"],))
        conn.execute("UPDATE carts SET coupon = NULL, delivery = 'standard' WHERE user_id = ?", (user["id"],))
    return get_order(user, number)


def _order_dict(conn, row) -> dict:
    items = conn.execute("SELECT product_id, name, price, quantity, final_sale FROM order_items WHERE order_id = ?",
                         (row["id"],)).fetchall()
    order = {k: row[k] for k in ("number", "status", "subtotal", "discount", "delivery_fee", "total", "coupon",
                                 "delivery", "payment_method", "created_at", "delivered_at")}
    order["shipping"] = {k: row[k] for k in ("full_name", "phone", "address", "city", "state", "pin")}
    order["items"] = [dict(i) | {"final_sale": bool(i["final_sale"])} for i in items]
    order["can_cancel"] = row["status"] == "Placed"
    order["can_return"] = _can_return(row, order["items"])
    return order


def _can_return(row, items) -> bool:
    if row["status"] != "Delivered" or not row["delivered_at"]:
        return False
    if any(i["final_sale"] for i in items):
        return False
    delivered_on = datetime.fromisoformat(row["delivered_at"]).date()
    return (now().date() - delivered_on).days <= RETURN_DAYS          # calendar days: day 14 is still allowed


def _find_order(conn, user, number: str):
    row = conn.execute("SELECT * FROM orders WHERE number = ?", (number,)).fetchone()
    if not row or (row["user_id"] != user["id"] and user["role"] != "admin"):
        raise AppError(404, "order_not_found", "Order not found.")      # never reveal other users' orders
    return row


def list_orders(user) -> list[dict]:
    with db.transaction() as conn:
        if user["role"] == "admin":
            rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
        else:
            rows = conn.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user["id"],)).fetchall()
        return [_order_dict(conn, r) for r in rows]


def get_order(user, number: str) -> dict:
    with db.transaction() as conn:
        return _order_dict(conn, _find_order(conn, user, number))


def cancel_order(user, number: str) -> dict:
    with db.transaction() as conn:
        row = _find_order(conn, user, number)
        if row["status"] != "Placed":
            raise AppError(409, "cannot_cancel", f"Orders that are {row['status']} cannot be cancelled.")
        conn.execute("UPDATE orders SET status = 'Cancelled' WHERE id = ?", (row["id"],))
        if not settings.BUGS:                               # BUG 4: stock is not given back
            for item in conn.execute("SELECT product_id, quantity FROM order_items WHERE order_id = ?", (row["id"],)):
                conn.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (item["quantity"], item["product_id"]))
    return get_order(user, number)


def request_return(user, number: str) -> dict:
    with db.transaction() as conn:
        row = _find_order(conn, user, number)
        order = _order_dict(conn, row)
        if row["status"] != "Delivered":
            raise AppError(409, "cannot_return", "Only delivered orders can be returned.")
        if any(i["final_sale"] for i in order["items"]):
            raise AppError(409, "final_sale", "Final Sale items cannot be returned.")
        if not order["can_return"]:
            raise AppError(409, "return_window_closed", f"Returns are possible within {RETURN_DAYS} days of delivery.")
        conn.execute("UPDATE orders SET status = 'Return requested' WHERE id = ?", (row["id"],))
    return get_order(user, number)


NEXT_STATUS = {"Placed": "Shipped", "Shipped": "Delivered"}


def admin_set_status(admin, number: str, status: str) -> dict:
    with db.transaction() as conn:
        row = _find_order(conn, admin, number)
        if NEXT_STATUS.get(row["status"]) != status:
            raise AppError(409, "invalid_status_change", f"An order that is {row['status']} cannot become {status}.",
                           "status")
        delivered_at = now().isoformat(timespec="seconds") if status == "Delivered" else None
        conn.execute("UPDATE orders SET status = ?, delivered_at = COALESCE(?, delivered_at) WHERE id = ?",
                     (status, delivered_at, row["id"]))
    return get_order(admin, number)


def orders_csv(user) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["order_number", "date", "status", "items", "total"])
    for o in list_orders(user):
        writer.writerow([o["number"], o["created_at"][:10], o["status"], sum(i["quantity"] for i in o["items"]),
                         f"{o['total']:.2f}"])
    return out.getvalue()


def backdate_delivery(number: str, days: int) -> None:
    """Test helper: pretend the order was delivered `days` ago (to test the 14-day return window)."""
    with db.transaction() as conn:
        delivered = (now() - timedelta(days=days)).isoformat(timespec="seconds")
        cur = conn.execute("UPDATE orders SET status = 'Delivered', delivered_at = ? WHERE number = ?", (delivered, number))
        if cur.rowcount == 0:
            raise AppError(404, "order_not_found", "Order not found.")
