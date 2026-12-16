"""Day 27: three ways to be logged in, and two users at once. ShopEasy must run on http://127.0.0.1:8000."""
import json
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import Browser, expect

ADMIN = ("admin@shopeasy.test", "Admin@123")
PASSWORD = "Passw0rd!"


@pytest.fixture(scope="session")
def base_url():
    return "http://127.0.0.1:8000"


@pytest.fixture(scope="session", autouse=True)
def fresh_data(playwright, base_url):
    """Seed data once per run. Each test below uses its OWN new customer, so tests do not disturb each other."""
    request = playwright.request.new_context(base_url=base_url)
    assert request.post("/api/test/reset").ok
    request.dispose()


@pytest.fixture(scope="session")
def api(playwright, base_url):
    request = playwright.request.new_context(base_url=base_url)
    yield request
    request.dispose()


# ---- Way 2 (section 3): log in through the UI ONCE, save the storage state, reuse it everywhere
@pytest.fixture(scope="session")
def admin_state(browser: Browser, base_url, tmp_path_factory) -> str:
    context = browser.new_context(base_url=base_url)
    page = context.new_page()
    page.goto("/login")
    page.get_by_label("Email").fill(ADMIN[0])
    page.get_by_label("Password").fill(ADMIN[1])
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Store")
    path = tmp_path_factory.mktemp("auth") / "admin.json"
    context.storage_state(path=path)              # cookies + local storage, as JSON
    context.close()
    return str(path)


@pytest.fixture
def admin_page(browser: Browser, admin_state, base_url):
    context = browser.new_context(storage_state=admin_state, base_url=base_url)   # starts logged in
    yield context.new_page()
    context.close()


# ---- Way 3 (section 3): log in through the API (no browser) and give the browser the session cookie
@pytest.fixture
def new_customer(api) -> dict:
    email = f"day27.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Day Seven", "email": email, "password": PASSWORD}).ok
    token = api.post("/api/auth/login", data={"email": email, "password": PASSWORD}).json()["token"]
    return {"email": email, "token": token}


@pytest.fixture
def customer_page(page, new_customer, base_url):
    page.context.add_cookies([{"name": "session", "value": new_customer["token"], "url": base_url}])
    return page


def saved_cookie_names(path: str) -> list[str]:
    return [c["name"] for c in json.loads(Path(path).read_text(encoding="utf-8"))["cookies"]]
