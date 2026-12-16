import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

LOGIN_ERRORS = read_data("login_errors.csv")


@pytest.mark.smoke
def test_customer_can_log_in(products):
    expect(products.header.user_name).to_have_text("Hi, Asha")


@pytest.mark.regression
@pytest.mark.parametrize("row", LOGIN_ERRORS, ids=[r["case"] for r in LOGIN_ERRORS])
def test_login_errors(login_page, row):
    login_page.login(row["email"], row["password"])
    expect(login_page.error).to_have_text(row["message"])
