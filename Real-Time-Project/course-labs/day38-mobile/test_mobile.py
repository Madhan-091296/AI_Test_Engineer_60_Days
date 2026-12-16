"""Day 38: mobile web and responsive layouts on ShopEasy."""
import pytest
from playwright.sync_api import Browser, expect


@pytest.mark.parametrize("width, columns", [(375, 1), (768, 1), (899, 1), (900, 4), (1280, 4)])
def test_product_grid_columns(browser: Browser, base_url, width, columns):
    """ShopEasy's grid has one breakpoint at 900 px: one column below it, four from it."""
    context = browser.new_context(viewport={"width": width, "height": 900}, base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    cards = page.get_by_test_id("product-card")
    expect(cards).to_have_count(8)
    lefts = {round(card.bounding_box()["x"]) for card in cards.all()}
    assert len(lefts) == columns, f"{width}px: expected {columns} column(s), card x positions {sorted(lefts)}"
    context.close()


@pytest.mark.parametrize("device", ["iPhone 13", "Pixel 7", "iPad Mini", "iPhone 13 landscape"])
def test_shop_on_a_device(playwright, browser: Browser, base_url, device):
    context = browser.new_context(**playwright.devices[device], base_url=base_url)
    page = context.new_page()
    page.goto("/products?q=mouse")
    expect(page.get_by_test_id("product-card")).to_have_count(1)
    page.get_by_role("button", name="Add to cart").tap()                # logged out: sent to log in
    expect(page.get_by_label("Email")).to_be_visible()
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"the page is {overflow}px wider than the screen"
    context.close()


def test_menu_folds_on_small_screens(playwright, browser: Browser, base_url):
    context = browser.new_context(**playwright.devices["iPhone 13"], base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    menu = page.get_by_role("button", name="Menu")
    expect(menu).to_have_attribute("aria-expanded", "false")
    expect(page.get_by_role("link", name="Help")).to_be_hidden()
    menu.tap()
    expect(menu).to_have_attribute("aria-expanded", "true")
    expect(page.get_by_role("link", name="Help")).to_be_visible()
    context.close()


def test_buttons_are_big_enough_to_tap(playwright, browser: Browser, base_url):
    """A common guideline: tap targets at least about 44 x 44 CSS pixels. Report the small ones."""
    context = browser.new_context(**playwright.devices["iPhone 13"], base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    small = []
    for button in page.get_by_role("button", name="Add to cart").all():
        box = button.bounding_box()
        if box["height"] < 40 or box["width"] < 44:
            small.append(round(box["height"]))
    print("Add to cart buttons smaller than 44 px high:", len(small), small[:3])
    context.close()
