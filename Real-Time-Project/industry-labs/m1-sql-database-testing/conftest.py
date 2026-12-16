"""Module 1 fixtures: ShopEasy with its own database file, the API, and a read-only view of the database.

The lab starts its own ShopEasy (the framework's AppServer helper), so the tests know exactly
which database file the app writes to, and no other run can change it.
"""
import sys
import uuid
from pathlib import Path

import pytest

REAL_TIME_PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REAL_TIME_PROJECT / "shopeasy-playwright-framework"))   # reuse the team's helper
from framework.utils.app_server import AppServer  # noqa: E402

from db import Db  # noqa: E402

PASSWORD = "Passw0rd!"
ADDRESS = {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
           "state": "Karnataka", "pin": "560001"}
UPI = {"payment_method": "upi", "upi_id": "asha@okbank"}


def pytest_addoption(parser):
    parser.addoption("--bugs-mode", action="store_true", help="start ShopEasy with its deliberate bugs")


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


@pytest.fixture(scope="session")
def seeded_db(shop, db):
    """The database after six real orders were placed through the API (some delivered, one cancelled)."""
    from seed_orders import seed
    seed(shop.url, quiet=True)
    return db


@pytest.fixture(scope="session")
def api(playwright, shop):
    context = playwright.request.new_context(base_url=shop.url, timeout=15_000)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def admin_token(api):
    return api.post("/api/auth/login", data={"email": "admin@shopeasy.test", "password": "Admin@123"}).json()["token"]


@pytest.fixture
def customer(api):
    """A brand-new customer: their email, password and API token."""
    email = f"db.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Db Tester", "email": email, "password": PASSWORD}).status == 201
    token = api.post("/api/auth/login", data={"email": email, "password": PASSWORD}).json()["token"]
    return {"email": email, "token": token, "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture
def new_product(api, admin_token):
    """A product made for one test (stock 10, Rs 500), so stock checks never depend on other tests."""
    headers = {"Authorization": f"Bearer {admin_token}"}
    product = api.post("/api/products", headers=headers, data={
        "name": f"DB Test Product {uuid.uuid4().hex[:6]}", "category": "Home", "price": 500.0, "stock": 10,
        "description": "Made by the Module 1 lab.", "final_sale": False}).json()
    yield product
    api.delete(f"/api/products/{product['id']}", headers=headers)
