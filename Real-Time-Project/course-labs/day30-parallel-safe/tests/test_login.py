import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

LOGIN_ERRORS = read_data("login_errors.csv")


@pytest.mark.smoke
def test_customer_can_log_in(login_page, customer):
    products = login_page.login(customer["email"], customer["password"])
    expect(products.header.user_name).to_have_text("Hi, Parallel")


@pytest.mark.regression
@pytest.mark.parametrize("row", LOGIN_ERRORS, ids=[r["case"] for r in LOGIN_ERRORS])
def test_login_errors(login_page, customer, row):
    # "NEW_CUSTOMER": use this test's own account. A wrong password on a SHARED account (Asha) would lock it
    # after five runs, and every later run would fail with "account locked".
    email = customer["email"] if row["email"] == "NEW_CUSTOMER" else row["email"]
    login_page.login(email, row["password"])
    expect(login_page.error).to_have_text(row["message"])
