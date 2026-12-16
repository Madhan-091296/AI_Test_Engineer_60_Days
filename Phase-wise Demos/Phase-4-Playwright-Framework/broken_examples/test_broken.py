"""Day 22: five tests that fail ON PURPOSE. Run: pytest broken_examples
Classify each failure (product bug / test bug / timing / order dependence), fix it, prove the fix.
These live outside tests/ so the normal suite stays green."""
from playwright.sync_api import Page, expect

from pages.pages import LoginPage


def test_1_wrong_locator(page: Page):
    page.goto("https://www.saucedemo.com")
    page.locator("#username").fill("standard_user", timeout=3000)
    page.locator("#password").fill("secret_sauce")
    page.locator("#login-button").click()
    expect(page.locator(".title")).to_have_text("Products")


def test_2_no_wait_with_plain_assert(page: Page):
    page.goto("https://the-internet.herokuapp.com/dynamic_loading/2")
    page.locator("#start button").click()
    # inner_text() reads once, immediately; the text appears ~5 s later
    assert page.locator("#finish").inner_text(timeout=1000) == "Hello World!"


def test_3_wrong_expectation(inventory):
    inventory.sort_by("Name (Z to A)")
    names = inventory.names.all_inner_texts()
    assert names == sorted(names)


def test_4a_add_backpack(inventory):
    inventory.add_to_cart("Sauce Labs Backpack")
    expect(inventory.cart_badge).to_have_text("1")


def test_4b_depends_on_previous_test(page: Page):
    # assumes test_4a's cart, but every test gets a NEW context: not logged in, empty cart
    page.goto("https://www.saucedemo.com/cart.html")
    expect(page.locator(".cart_item")).to_have_count(1, timeout=3000)


def test_5_checkout_total(inventory):
    checkout = (inventory.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bolt T-Shirt")
                .open_cart().checkout().fill_details("Asha", "Rao", "560001"))
    expect(checkout.total).to_have_text("Total: $32.39", timeout=3000)
