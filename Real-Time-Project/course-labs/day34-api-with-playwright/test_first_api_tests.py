"""Day 34: first API tests with Playwright's APIRequestContext, on ShopEasy (http://127.0.0.1:8000).
No browser is started: run with  pytest test_first_api_tests.py"""
import time
import uuid

import pytest
from playwright.sync_api import APIRequestContext, Playwright, expect

BASE = "http://127.0.0.1:8000"


@pytest.fixture(scope="module")
def api(playwright: Playwright) -> APIRequestContext:
    context = playwright.request.new_context(base_url=BASE, extra_http_headers={"Accept": "application/json"},
                                             timeout=15_000)
    yield context
    context.dispose()


@pytest.fixture
def token(api) -> str:
    """A new customer for this test, logged in through the API."""
    email = f"api.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Api Tester", "email": email, "password": "Passw0rd!"}).status == 201
    return api.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health(api):
    response = api.get("/api/health")
    expect(response).to_be_ok()
    assert response.json()["status"] == "ok"


def test_query_parameters(api):
    response = api.get("/api/products", params={"category": "Books", "sort": "price_asc"})   # ?category=Books&sort=price_asc
    assert response.status == 200
    assert response.headers["content-type"].startswith("application/json")
    books = response.json()["items"]
    assert {b["category"] for b in books} == {"Books"}
    prices = [b["price"] for b in books]
    assert prices == sorted(prices)


def test_one_product_and_not_found(api):
    assert api.get("/api/products/1").json()["name"] == "Wireless Mouse"
    missing = api.get("/api/products/999999")
    assert missing.status == 404 and not missing.ok
    assert missing.json() == {"error": {"code": "product_not_found", "message": "Product not found."}}


def test_login_returns_a_token_and_wrong_password_does_not(api, token):
    assert len(token) > 20
    # a wrong password on its OWN new account: on a shared one (Asha), five runs would lock it (Day 30)
    email = f"api.{uuid.uuid4().hex[:8]}@shopeasy.test"
    api.post("/api/auth/register", data={"name": "Api Tester", "email": email, "password": "Passw0rd!"})
    wrong = api.post("/api/auth/login", data={"email": email, "password": "nope"})
    assert wrong.status == 401 and wrong.json()["error"]["code"] == "invalid_credentials"


def test_cart_needs_a_token(api, token):
    assert api.get("/api/cart").status == 401
    assert api.get("/api/cart", headers=auth(token)).status == 200


def test_add_to_cart_and_coupon(api, token):
    cart = api.post("/api/cart/items", data={"product_id": 1, "quantity": 2}, headers=auth(token))
    assert cart.status == 201
    assert cart.json()["subtotal"] == 1598.0                               # 2 x Rs 799
    with_coupon = api.post("/api/cart/coupon", data={"code": "first10"}, headers=auth(token)).json()
    assert with_coupon["discount"] == 159.8 and with_coupon["total"] == 1438.2


@pytest.mark.parametrize("body, status, code", [
    ({"product_id": 1, "quantity": 0}, 422, "invalid_quantity"),
    ({"product_id": 1, "quantity": 11}, 422, "invalid_quantity"),
    ({"product_id": 4, "quantity": 1}, 409, "out_of_stock"),          # the USB-C charger has no stock
    ({"product_id": "one"}, 422, "invalid_product_id"),
], ids=["zero", "eleven", "out_of_stock", "text_id"])
def test_cart_errors(api, token, body, status, code):
    response = api.post("/api/cart/items", data=body, headers=auth(token))
    assert response.status == status
    assert response.json()["error"]["code"] == code


def test_security_headers(api):
    headers = api.get("/products").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "SAMEORIGIN"


def test_response_time(api):
    start = time.perf_counter()
    api.get("/api/products/1")
    assert time.perf_counter() - start < 1.0
