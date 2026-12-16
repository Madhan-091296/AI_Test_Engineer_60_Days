"""Login tests: smoke, data-driven negatives from CSV, and an access check after logout."""
import re

import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

LOGIN_ERRORS = read_data("login_errors.csv")


@pytest.mark.smoke
def test_valid_login_opens_products_page(login_page, config):
    inventory = login_page.login(config["users"]["standard"], config["password"])
    expect(inventory.page).to_have_url(re.compile(r"/inventory\.html$"))
    expect(inventory.title).to_have_text("Products")


@pytest.mark.regression
@pytest.mark.parametrize("row", LOGIN_ERRORS, ids=[r["case"] for r in LOGIN_ERRORS])
def test_login_errors(login_page, row):
    login_page.login(row["username"], row["password"])
    expect(login_page.error).to_have_text(row["expected_error"])


@pytest.mark.regression
def test_inventory_not_reachable_after_logout(inventory):
    inventory.header.logout()
    login = inventory.page
    expect(login.get_by_role("button", name="Login")).to_be_visible()
    login.goto("/inventory.html")
    # Sauce Demo sends you back to the login page with an error instead of showing products
    expect(login.get_by_test_id("error")).to_contain_text(
        "You can only access '/inventory.html' when you are logged in")
