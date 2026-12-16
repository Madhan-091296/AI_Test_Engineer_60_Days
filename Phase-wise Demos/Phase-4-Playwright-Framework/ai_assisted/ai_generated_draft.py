"""A realistic AI-generated draft WITH FLAWS, for the Day 21 review exercise.
Do not fix this file; compare it with tests/test_shopping.py. Not collected by Pytest."""
import time

from playwright.sync_api import Page


def test_checkout_tax(page: Page):
    page.goto("https://www.saucedemo.com")
    page.fill("#user-name", "standard_user")
    page.fill("#password", "secret_sauce")
    page.click("#login-button")
    time.sleep(3)                                            # flaw: sleep
    page.click("#add-to-cart-sauce-labs-backpack")
    page.click("#add-to-cart-sauce-labs-bike-light")
    page.click(".shopping_cart_link")
    page.click("#checkout_button")                           # flaw: invented locator
    page.fill("#first-name", "Asha")
    page.fill("#last-name", "Rao")
    page.fill("#postal-code", "560001")
    page.click("#continue")
    text = page.inner_text(".summary_total_label")
    assert "Total" in text                                   # flaw: weak assertion
    item_total = float(page.inner_text(".summary_subtotal_label").split("$")[1])
    tax = float(page.inner_text(".summary_tax_label").split("$")[1])
    assert tax == item_total * 0.08                          # flaw: float compare without rounding
    try:
        page.click("#finish")
    except Exception:
        pass                                                 # flaw: swallows failures
