"""Day 30: the Day 24 fixtures, made safe for parallel runs (pytest -n 4).

What changed:
- NO reset of the shared database: with 4 workers, one worker's reset would wipe another worker's data mid-test.
- Every test gets its OWN customer (registered and logged in through the API) and, when it needs one, its OWN product,
  which is deleted afterwards. Tests never share an account, a cart or stock.
"""
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils import data_builders
from utils.config_reader import get_config


@pytest.fixture(scope="session")
def config():
    return get_config()


@pytest.fixture(scope="session")
def base_url(config):
    return config["base_url"]


@pytest.fixture(scope="session", autouse=True)
def settings(config):
    expect.set_options(timeout=config["timeout_ms"])


@pytest.fixture(scope="session")
def api(playwright, base_url):
    """One API connection per worker (session fixtures run once PER WORKER with pytest-xdist)."""
    request = playwright.request.new_context(base_url=base_url)
    yield request
    request.dispose()


@pytest.fixture(scope="session")
def admin_headers(api, config):
    admin = config["admin"]
    token = api.post("/api/auth/login", data={"email": admin["email"], "password": admin["password"]}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def customer(api) -> dict:
    """A brand-new customer for this test only."""
    details = data_builders.new_customer_details()
    assert api.post("/api/auth/register", data=details).ok
    details["token"] = api.post("/api/auth/login", data={"email": details["email"], "password": details["password"]}).json()["token"]
    return details


@pytest.fixture
def product_factory(api, admin_headers):
    """make(price=..., stock=...) creates a product for this test; every product is deleted afterwards."""
    created = []

    def make(**overrides) -> dict:
        response = api.post("/api/products", data=data_builders.product(**overrides), headers=admin_headers)
        assert response.ok, response.text()
        created.append(response.json()["id"])
        return response.json()

    yield make
    for product_id in created:
        api.delete(f"/api/products/{product_id}", headers=admin_headers)


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def products(page, customer, base_url) -> ProductsPage:
    """Logged in as this test's own customer (session cookie from the API login), on the products page."""
    page.context.add_cookies([{"name": "session", "value": customer["token"], "url": base_url}])
    return ProductsPage(page).open()
