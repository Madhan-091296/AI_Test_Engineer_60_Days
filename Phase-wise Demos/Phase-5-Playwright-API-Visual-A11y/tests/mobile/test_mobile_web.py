"""Day 28: mobile web. Emulate phones and tablets (screen size, pixel density, touch, user agent),
check responsive layouts, and use touch gestures. Emulation is not a real device: see the Day 28 notes."""
import pytest
from playwright.sync_api import Browser, Page, expect

pytestmark = pytest.mark.mobile
SAUCE = "https://www.saucedemo.com"


def login(page: Page):
    page.goto(SAUCE)
    page.get_by_placeholder("Username").fill("standard_user")
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.get_by_role("button", name="Login").click()
    expect(page.get_by_test_id("inventory-item")).to_have_count(6)


@pytest.mark.parametrize("device", ["iPhone 13", "Pixel 7", "iPad Mini", "iPhone 13 landscape"])
def test_shopping_on_devices(playwright, browser: Browser, device):
    context = browser.new_context(**playwright.devices[device])
    page = context.new_page()
    login(page)
    page.get_by_test_id("inventory-item").filter(has_text="Sauce Labs Backpack") \
        .get_by_role("button", name="Add to cart").tap()            # a finger tap: devices have touch
    expect(page.get_by_test_id("shopping-cart-badge")).to_have_text("1")
    page.get_by_role("button", name="Open Menu").tap()
    expect(page.get_by_test_id("logout-sidebar-link")).to_be_visible()
    context.close()


@pytest.mark.parametrize("width, columns", [(375, 1), (768, 1), (1280, 2)])
def test_product_grid_is_responsive(browser: Browser, width, columns):
    """At phone and tablet widths the products are in one column; on a desktop, in two."""
    context = browser.new_context(viewport={"width": width, "height": 900})
    page = context.new_page()
    login(page)
    items = page.get_by_test_id("inventory-item")
    lefts = {round(items.nth(i).bounding_box()["x"]) for i in range(items.count())}
    assert len(lefts) == columns, f"{width}px wide: expected {columns} column(s), item x positions {sorted(lefts)}"
    context.close()


def test_no_horizontal_scrolling_on_a_phone(playwright, browser: Browser):
    context = browser.new_context(**playwright.devices["iPhone 13"])
    page = context.new_page()
    login(page)
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"page is {overflow}px wider than the screen: users must scroll sideways"
    context.close()
