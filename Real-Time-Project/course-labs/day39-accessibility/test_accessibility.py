"""Day 39: accessibility on ShopEasy: axe-core scans, a keyboard-only checkout, ARIA snapshots, focus."""
import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

WCAG = {"wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"}


def wcag_violations(page: Page) -> list[str]:
    results = Axe().run(page).response["violations"]
    return [f"{v['id']}: {len(v['nodes'])} element(s)" for v in results if WCAG & set(v["tags"])]


@pytest.mark.parametrize("path", ["/login", "/register", "/products", "/products/1", "/help", "/terms"])
def test_public_pages_meet_wcag_aa(page: Page, path):
    page.goto(path)
    if path == "/products":
        expect(page.get_by_test_id("product-card")).to_have_count(8)
    assert wcag_violations(page) == []


def test_cart_and_checkout_meet_wcag_aa(customer_page: Page):
    customer_page.request.post("/api/cart/items", data={"product_id": 1, "quantity": 1})
    for path in ["/cart", "/checkout"]:
        customer_page.goto(path)
        expect(customer_page.get_by_role("heading", level=1)).to_be_visible()
        assert wcag_violations(customer_page) == [], path


def test_a_broken_page_is_caught(page: Page):
    """Prove the scan works: remove the Email label and scan again."""
    page.goto("/login")
    page.evaluate("document.querySelector('label[for=email]').remove()")
    assert any(v.startswith("label") for v in wcag_violations(page))


def test_skip_link_is_the_first_tab_stop(page: Page):
    page.goto("/products")
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()


def test_search_with_the_keyboard_only(page: Page):
    page.goto("/products")
    page.get_by_label("Search products").focus()
    page.keyboard.type("lamp")
    page.keyboard.press("Enter")                       # submits the search form
    expect(page.get_by_test_id("product-name")).to_have_text(["Desk Lamp"])


def test_checkout_form_as_a_screen_reader_hears_it(customer_page: Page):
    customer_page.request.post("/api/cart/items", data={"product_id": 1, "quantity": 1})
    customer_page.goto("/checkout")
    expect(customer_page.get_by_role("group", name="Payment")).to_match_aria_snapshot("""
        - group "Payment":
          - radio "UPI" [checked]
          - radio "Credit or debit card"
          - radio "Net banking"
          - radio "Cash on delivery"
    """)


def test_errors_are_announced(page: Page):
    """Error messages use role="alert", so screen readers announce them at once."""
    page.goto("/login")
    page.get_by_label("Email").fill("nobody@shopeasy.test")       # unknown email: same message, and no real
                                                                  # account collects failed logins (5 lock it)
    page.get_by_label("Password").fill("wrong")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_role("alert")).to_have_text("Email or password is incorrect.")
