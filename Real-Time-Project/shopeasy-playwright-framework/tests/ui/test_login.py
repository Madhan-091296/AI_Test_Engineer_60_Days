"""REQ-AUTH in the browser: log in, errors, locked accounts, coming back to the page you wanted, log out."""
import re

import pytest
from playwright.sync_api import expect

from framework.data import builders
from framework.pages.cart_page import CartPage
from framework.pages.login_page import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_customer_logs_in(page, customer):
    products = LoginPage(page).open().login(customer.email, customer.password)
    expect(page).to_have_url(re.compile(r"/products(\?|$)"))         # the list adds ?q=...&sort=... to the URL
    expect(products.header.user_name).to_have_text("Hi, Test")


@pytest.mark.parametrize("email, password, message", [
    ("asha@shopeasy.test", "Wrong-pass1!", "Email or password is incorrect."),
    ("nobody@shopeasy.test", builders.PASSWORD, "Email or password is incorrect."),
    ("locked@shopeasy.test", builders.PASSWORD, "Your account is locked. Contact support."),
], ids=["wrong_password", "unknown_email", "locked_account"])
def test_login_errors(page, email, password, message):
    login = LoginPage(page).open()
    login.login(email, password)
    expect(login.error).to_have_text(message)
    expect(login.email).to_have_value(email)              # the email is kept, the password is not
    expect(login.password).to_be_empty()


def test_login_returns_to_the_page_you_wanted(page, customer):
    page.goto("/cart")                                    # not logged in: sent to the login page
    expect(page).to_have_url(re.compile(r"/login\?next=/cart"))
    LoginPage(page).login(customer.email, customer.password)
    expect(page).to_have_url(re.compile(r"/cart$"))
    expect(CartPage(page).empty).to_be_visible()


def test_logout(customer_page):
    page = customer_page
    page.goto("/products")
    LoginPage(page).header.logout()
    expect(page).to_have_url(re.compile(r"/login$"))
    page.goto("/cart")
    expect(page).to_have_url(re.compile(r"/login"))      # the session is really gone
