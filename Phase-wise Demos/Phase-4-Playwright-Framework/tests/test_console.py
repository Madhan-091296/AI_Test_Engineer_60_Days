"""Day 22: catch JavaScript errors the user never sees. A page can look fine while its code is failing."""
import pytest
from playwright.sync_api import expect

from pages.pages import LoginPage


@pytest.mark.regression
def test_no_javascript_errors_while_shopping(login_page, page_errors):
    inventory = login_page.login("standard_user", "secret_sauce")
    inventory.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bolt T-Shirt")
    expect(inventory.cart_badge).to_have_text("2")
    assert page_errors == [], f"JavaScript errors: {page_errors}"


@pytest.mark.regression
def test_error_user_bug_is_caught(page):
    """error_user has deliberate bugs: the page shows no message, but the browser reports an error."""
    inventory = LoginPage(page).open().login("error_user", "secret_sauce")
    with page.expect_event("pageerror") as error_info:      # listen, then act
        inventory.add_to_cart("Sauce Labs Bolt T-Shirt")
    assert "Failed to add item to the cart" in str(error_info.value)
