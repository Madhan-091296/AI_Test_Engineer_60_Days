"""Every business rule in docs/requirements.md, checked through the API."""
import pytest

from shopeasy_app import settings
from tests.conftest import ADDRESS, login


def add(client, headers, product_id, quantity=1):
    return client.post("/api/cart/items", json={"product_id": product_id, "quantity": quantity}, headers=headers)


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_login_and_wrong_password(client):
    assert client.post("/api/auth/login", json={"email": "asha@shopeasy.test", "password": "Passw0rd!"}).status_code == 200
    r = client.post("/api/auth/login", json={"email": "asha@shopeasy.test", "password": "wrong"})
    assert r.status_code == 401 and r.json()["error"]["code"] == "invalid_credentials"


def test_locked_account(client):
    r = client.post("/api/auth/login", json={"email": "locked@shopeasy.test", "password": "Passw0rd!"})
    assert r.status_code == 423


def test_five_failures_lock_the_account(client):
    for _ in range(5):
        client.post("/api/auth/login", json={"email": "ravi@shopeasy.test", "password": "nope"})
    r = client.post("/api/auth/login", json={"email": "ravi@shopeasy.test", "password": "Passw0rd!"})
    assert r.json()["error"]["code"] == "account_locked"


@pytest.mark.parametrize("password", ["short1!", "longpassword!", "longpassword1"])
def test_weak_passwords_rejected(client, password):
    r = client.post("/api/auth/register", json={"name": "New User", "email": "n@shopeasy.test", "password": password})
    assert r.json()["error"]["code"] == "weak_password"


def test_search_is_case_insensitive(client):
    names = [p["name"] for p in client.get("/api/products?q=MOUSE").json()["items"]]
    assert names == ["Wireless Mouse"]


def test_pagination(client):
    first, second = client.get("/api/products").json(), client.get("/api/products?page=2").json()
    assert first["total"] == 12 and first["pages"] == 2 and len(first["items"]) == 8 and len(second["items"]) == 4


def test_out_of_stock_cannot_be_added(client, asha):
    assert add(client, asha, 4).json()["error"]["code"] == "out_of_stock"


def test_quantity_limited_by_stock(client, asha):
    assert add(client, asha, 7, 4).json()["error"]["code"] == "not_enough_stock"   # only 3 left


def test_first10_capped_at_200(client, asha):
    add(client, asha, 3, 1)                                    # Rs 7,999 -> 10% = 799.90, capped at 200
    cart = client.post("/api/cart/coupon", json={"code": "first10"}, headers=asha).json()
    assert cart["discount"] == 200 and cart["total"] == 7799


def test_express_delivery_fee(client, asha):
    add(client, asha, 1)
    cart = client.put("/api/cart/delivery", json={"delivery": "express"}, headers=asha).json()
    assert cart["delivery_fee"] == 149 and cart["total"] == 799 + 149


def test_place_order_and_stock_goes_down(client, asha):
    add(client, asha, 2, 2)
    order = client.post("/api/orders", json=ADDRESS, headers=asha)
    assert order.status_code == 201 and order.json()["number"].startswith("SE-")
    assert client.get("/api/products/2").json()["stock"] == 8
    assert client.get("/api/cart", headers=asha).json()["items"] == []


def test_first10_only_for_first_order(client, asha):
    add(client, asha, 1)
    client.post("/api/orders", json=ADDRESS, headers=asha)
    add(client, asha, 1)
    assert client.post("/api/cart/coupon", json={"code": "FIRST10"}, headers=asha).status_code == 422


def test_cod_limit(client, asha):
    add(client, asha, 3)                                        # Rs 7,999
    r = client.post("/api/orders", json=ADDRESS | {"payment_method": "cod"}, headers=asha)
    assert r.json()["error"]["code"] == "cod_not_available"


@pytest.mark.parametrize("field, value, code", [
    ("phone", "5876543210", "invalid_phone"), ("pin", "060001", "invalid_pin"), ("state", "Goa", "invalid_state"),
])
def test_address_validation(client, asha, field, value, code):
    add(client, asha, 1)
    assert client.post("/api/orders", json=ADDRESS | {field: value}, headers=asha).json()["error"]["code"] == code


def test_card_luhn(client, asha):
    add(client, asha, 1)
    card = ADDRESS | {"payment_method": "card", "card_number": "4111111111111112", "card_expiry": "12/40", "card_cvv": "123"}
    assert client.post("/api/orders", json=card, headers=asha).json()["error"]["code"] == "invalid_card_number"
    card["card_number"] = "4111 1111 1111 1111"
    assert client.post("/api/orders", json=card, headers=asha).status_code == 201


def test_other_users_order_is_hidden(client, asha):
    add(client, asha, 1)
    number = client.post("/api/orders", json=ADDRESS, headers=asha).json()["number"]
    ravi = login(client, "ravi@shopeasy.test")
    assert client.get(f"/api/orders/{number}", headers=ravi).status_code == 404


def test_cancel_gives_stock_back(client, asha):
    add(client, asha, 2, 2)
    number = client.post("/api/orders", json=ADDRESS, headers=asha).json()["number"]
    client.post(f"/api/orders/{number}/cancel", headers=asha)
    assert client.get("/api/products/2").json()["stock"] == 10


def test_return_window_and_final_sale(client, asha):
    add(client, asha, 1)
    number = client.post("/api/orders", json=ADDRESS, headers=asha).json()["number"]
    client.post(f"/api/test/orders/{number}/delivered?days_ago=15")
    assert client.post(f"/api/orders/{number}/return", headers=asha).json()["error"]["code"] == "return_window_closed"
    client.post(f"/api/test/orders/{number}/delivered?days_ago=3")
    assert client.post(f"/api/orders/{number}/return", headers=asha).json()["status"] == "Return requested"


def test_admin_only_product_changes(client, asha, admin):
    new = {"name": "Phone Stand", "category": "Electronics", "price": 349, "stock": 5}
    assert client.post("/api/products", json=new, headers=asha).status_code == 403
    assert client.post("/api/products", json=new, headers=admin).status_code == 201
    assert client.post("/api/products", json=new | {"price": -1}, headers=admin).status_code == 422


def test_status_flow(client, asha, admin):
    add(client, asha, 1)
    number = client.post("/api/orders", json=ADDRESS, headers=asha).json()["number"]
    status = lambda s: client.patch(f"/api/orders/{number}/status", json={"status": s}, headers=admin)  # noqa: E731
    assert status("Delivered").status_code == 409
    assert status("Shipped").status_code == 200 and status("Delivered").json()["can_return"] is True


def test_bugs_mode_switches_bugs_on(client, asha):
    settings.BUGS = True
    add(client, asha, 3)
    cart = client.post("/api/cart/coupon", json={"code": "FIRST10"}, headers=asha).json()
    assert cart["discount"] == 799.9                            # BUG 1: no cap
    assert client.get("/api/products?q=mouse").json()["total"] == 0   # BUG 3: case-sensitive search
