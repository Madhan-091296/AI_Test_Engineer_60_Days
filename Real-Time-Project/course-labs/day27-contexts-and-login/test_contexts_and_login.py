import uuid

import pytest
from playwright.sync_api import Browser, expect

from conftest import saved_cookie_names


def test_saved_state_holds_the_session_cookie(admin_state):
    assert "session" in saved_cookie_names(admin_state)


def test_admin_starts_logged_in(admin_page):
    admin_page.goto("/admin")
    expect(admin_page.get_by_role("heading", name="Admin", level=1)).to_be_visible()


def test_customer_logged_in_through_the_api(customer_page, new_customer):
    customer_page.goto("/profile")
    expect(customer_page.get_by_test_id("profile-email")).to_have_text(new_customer["email"])


def test_logged_out_visitor_is_sent_to_login(page, base_url):
    page.goto("/orders")                                   # a brand-new context: no cookies at all
    expect(page).to_have_url(f"{base_url}/login?next=/orders")


def test_two_customers_have_separate_carts(browser: Browser, api, base_url):
    """Two people at the same time = two contexts in one browser."""
    pages = []
    for _ in range(2):
        email = f"day27.{uuid.uuid4().hex[:8]}@shopeasy.test"
        api.post("/api/auth/register", data={"name": "Two Users", "email": email, "password": "Passw0rd!"})
        token = api.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]
        context = browser.new_context(base_url=base_url)
        context.add_cookies([{"name": "session", "value": token, "url": base_url}])
        pages.append(context.new_page())
    first, second = pages
    first.goto("/products?q=mouse")
    first.get_by_role("button", name="Add to cart").click()
    expect(first.get_by_test_id("cart-badge")).to_have_text("1")
    second.goto("/products")
    expect(second.get_by_test_id("product-card")).to_have_count(8)
    expect(second.get_by_test_id("cart-badge")).to_be_hidden()        # the second customer's cart is empty
    for p in pages:
        p.context.close()


def test_admin_and_customer_together(admin_page, customer_page):
    """A customer cannot open the admin page; the admin can. Same browser, separate contexts."""
    customer_page.goto("/admin")
    expect(customer_page.get_by_test_id("forbidden")).to_be_visible()
    admin_page.goto("/admin")
    expect(admin_page.get_by_test_id("admin-product-row")).to_have_count(12)
