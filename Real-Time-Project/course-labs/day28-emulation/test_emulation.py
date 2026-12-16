"""Day 28: emulate the user's world on ShopEasy. ShopEasy must run on http://127.0.0.1:8000."""
from datetime import datetime

from playwright.sync_api import Browser, expect


def test_fixed_clock_changes_the_footer_year(page):
    page.clock.set_fixed_time(datetime(2030, 1, 15, 10, 0))     # before goto: the page sees 2030 from the start
    page.goto("/products")
    expect(page.get_by_test_id("footer-copy")).to_contain_text("2030")


def test_offline_shows_the_error_and_retry_recovers(page):
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    page.context.set_offline(True)                               # the connection drops
    page.get_by_label("Search products").fill("mouse")
    page.get_by_role("button", name="Search").click()
    expect(page.get_by_test_id("load-error")).to_be_visible()
    page.context.set_offline(False)                              # back online
    page.get_by_role("button", name="Try again").click()
    expect(page.get_by_test_id("product-name")).to_have_text(["Wireless Mouse"])


def test_phone_shows_a_menu_button(playwright, browser: Browser, base_url):
    context = browser.new_context(**playwright.devices["Pixel 7"], base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    expect(page.get_by_role("link", name="Help")).to_be_hidden()
    page.get_by_role("button", name="Menu").tap()
    expect(page.get_by_role("link", name="Help")).to_be_visible()
    context.close()


def test_indian_locale_and_time_zone(browser: Browser, base_url):
    """The browser formats numbers the Indian way (1,23,456.5), but ShopEasy always shows Rs 1,299.00:
    a question for the team, not a test failure."""
    context = browser.new_context(locale="hi-IN", timezone_id="Asia/Kolkata", base_url=base_url)
    page = context.new_page()
    page.goto("/products/10")
    language, zone, number = page.evaluate(
        "[navigator.language, Intl.DateTimeFormat().resolvedOptions().timeZone, (123456.5).toLocaleString()]")
    assert language == "hi-IN" and zone in ("Asia/Kolkata", "Asia/Calcutta") and number == "1,23,456.5"
    expect(page.get_by_test_id("product-price")).to_have_text("Rs 1,299.00")
    context.close()


def test_dark_mode_preference(browser: Browser, base_url):
    context = browser.new_context(color_scheme="dark", base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    assert page.evaluate("matchMedia('(prefers-color-scheme: dark)').matches") is True
    context.close()
