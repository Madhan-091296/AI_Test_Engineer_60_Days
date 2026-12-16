import uuid

import pytest


def pytest_addoption(parser):
    parser.addoption("--update-snapshots", action="store_true", help="save new visual baselines")


@pytest.fixture(scope="session")
def base_url():
    return "http://127.0.0.1:8000"


@pytest.fixture
def customer_page(page, base_url):
    """A new customer, logged in through the API, with the session cookie in the browser."""
    email = f"lab.{uuid.uuid4().hex[:8]}@shopeasy.test"
    page.request.post("/api/auth/register", data={"name": "Lab Tester", "email": email, "password": "Passw0rd!"})
    token = page.request.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]
    page.context.add_cookies([{"name": "session", "value": token, "url": base_url}])
    return page
