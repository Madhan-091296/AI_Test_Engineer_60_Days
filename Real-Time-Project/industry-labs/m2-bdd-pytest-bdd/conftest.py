"""BDD lab: ShopEasy for the run, plus the steps every feature shares ("Given I am logged in...").

Steps are thin: each one calls the framework's page objects or the API. Gherkin describes WHAT,
page objects know HOW. That split is what keeps a BDD suite maintainable.
"""
import sys
import uuid
from pathlib import Path

import pytest
from pytest_bdd import given, parsers

REAL_TIME_PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REAL_TIME_PROJECT / "shopeasy-playwright-framework"))   # reuse the team's page objects
from framework.utils.app_server import AppServer  # noqa: E402

PASSWORD = "Passw0rd!"


def pytest_addoption(parser):
    parser.addoption("--bugs-mode", action="store_true", help="start ShopEasy with its deliberate bugs")


@pytest.fixture(scope="session")
def app_url(request):
    server = AppServer(REAL_TIME_PROJECT / "shopeasy-app", bugs=request.config.getoption("--bugs-mode")).start()
    yield server.url
    server.stop()


@pytest.fixture(scope="session")
def base_url(app_url):
    return app_url                          # pytest-playwright: page.goto("/cart") works


@pytest.fixture(scope="session", autouse=True)
def test_ids(playwright):
    playwright.selectors.set_test_id_attribute("data-testid")


@pytest.fixture(scope="session")
def api(playwright, app_url):
    context = playwright.request.new_context(base_url=app_url, timeout=15_000)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def product_ids(api):
    """Feature files say "Wireless Mouse"; the API needs 1. Look the ids up once."""
    products = api.get("/api/products", params={"page": 1}).json()["items"]
    products += api.get("/api/products", params={"page": 2}).json()["items"]
    return {p["name"]: p["id"] for p in products}


def register(api) -> dict:
    email = f"bdd.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Test Customer", "email": email,
                                                 "password": PASSWORD}).status == 201
    token = api.post("/api/auth/login", data={"email": email, "password": PASSWORD}).json()["token"]
    return {"email": email, "password": PASSWORD, "headers": {"Authorization": f"Bearer {token}"}, "token": token}


# ---------------------------------------------------------------- shared steps
@given("a registered customer", target_fixture="customer")
def a_registered_customer(api):
    return register(api)


@given("I am logged in as a new customer", target_fixture="customer")
def logged_in_customer(api, page, app_url):
    customer = register(api)
    page.context.add_cookies([{"name": "session", "value": customer["token"], "url": app_url}])  # skip the form
    return customer


@given(parsers.parse('my cart has {quantity:d} "{product}"'))
def cart_has(api, customer, product_ids, quantity, product):
    """Set-up through the API: fast and reliable. Only the behaviour under test goes through the UI."""
    response = api.post("/api/cart/items", headers=customer["headers"],
                        data={"product_id": product_ids[product], "quantity": quantity})
    assert response.status == 201, response.text()


@given("I have already placed an order")
def already_ordered(api, customer, product_ids):
    api.post("/api/cart/items", headers=customer["headers"], data={"product_id": product_ids["Ceramic Coffee Mug"]})
    order = api.post("/api/orders", headers=customer["headers"], data={
        "full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
        "state": "Karnataka", "pin": "560001", "payment_method": "upi", "upi_id": "asha@okbank"})
    assert order.status == 201, order.text()
