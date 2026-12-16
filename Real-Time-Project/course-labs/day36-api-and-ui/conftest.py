import uuid

import pytest


@pytest.fixture(scope="session")
def base_url():
    return "http://127.0.0.1:8000"


@pytest.fixture
def logged_in_page(page, base_url):
    """A new customer, registered through page.request (which shares the page's cookies), then logged in through the UI."""
    email = f"hybrid.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert page.request.post("/api/auth/register", data={"name": "Hybrid Tester", "email": email, "password": "Passw0rd!"}).ok
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    page.get_by_test_id("user-name").wait_for()
    return page
