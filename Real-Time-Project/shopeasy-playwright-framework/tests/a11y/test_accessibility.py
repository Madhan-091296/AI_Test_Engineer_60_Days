"""Accessibility: axe-core scans of the key pages (WCAG 2.2 A and AA), plus a keyboard-only journey."""
import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

from framework.api.client import ok

pytestmark = pytest.mark.a11y
WCAG = {"wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"}


def wcag_violations(page) -> list[str]:
    results = Axe().run(page).response["violations"]
    return [f"{v['id']} ({len(v['nodes'])} elements)" for v in results if WCAG & set(v["tags"])]


@pytest.mark.parametrize("path", ["/login", "/register", "/products", "/products/1", "/help"])
def test_public_pages(page, path):
    page.goto(path)
    page.get_by_role("main").wait_for()
    if path == "/products":
        expect(page.get_by_test_id("product-card")).to_have_count(8)
    assert wcag_violations(page) == []


def test_cart_and_checkout(customer, customer_page):
    ok(customer.api.cart.add(1, 2))
    for path in ["/cart", "/checkout"]:
        customer_page.goto(path)
        expect(customer_page.get_by_role("heading", level=1)).to_be_visible()
        customer_page.wait_for_load_state("load")
        assert wcag_violations(customer_page) == [], path


def test_log_in_with_the_keyboard_only(page, customer):
    page.goto("/login")
    page.get_by_label("Email").focus()
    page.keyboard.type(customer.email)
    page.keyboard.press("Tab")
    expect(page.get_by_label("Password")).to_be_focused()
    page.keyboard.type(customer.password)
    page.keyboard.press("Enter")
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Test")


def test_login_form_for_screen_readers(page):
    page.goto("/login")
    expect(page.locator("form")).to_match_aria_snapshot("""
        - text: Email
        - textbox "Email"
        - text: Password
        - textbox "Password"
        - button "Log in"
    """)
