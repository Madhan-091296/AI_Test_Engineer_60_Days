"""Day 23: browser contexts. Two users at once, a phone, and a new tab, all in one browser."""
from playwright.sync_api import Browser, Page, expect

from pages.pages import LoginPage


def test_two_users_have_separate_carts(browser: Browser):
    contexts = [browser.new_context(), browser.new_context()]     # like two private windows
    user_a, user_b = (c.new_page() for c in contexts)
    for page in (user_a, user_b):
        LoginPage(page).open().login("standard_user", "secret_sauce")
    user_a.locator("#add-to-cart-sauce-labs-backpack").click()
    expect(user_a.locator(".shopping_cart_badge")).to_have_text("1")
    expect(user_b.locator(".shopping_cart_badge")).to_be_hidden()  # B's cookies are separate
    for c in contexts:
        c.close()


def test_mobile_login(playwright, browser: Browser):
    context = browser.new_context(**playwright.devices["iPhone 13"])   # size, user agent, touch
    page = context.new_page()
    LoginPage(page).open().login("standard_user", "secret_sauce")
    expect(page.locator("#react-burger-menu-btn")).to_be_visible()
    context.close()


def test_new_tab(page: Page):
    page.goto("https://the-internet.herokuapp.com/windows")
    with page.context.expect_page() as new_page_info:
        page.get_by_text("Click Here").click()
    expect(new_page_info.value.locator("h3")).to_have_text("New Window")
