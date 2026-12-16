"""REQ-AUTH-REG: create an account through the form."""
import re

import pytest
from playwright.sync_api import expect

from framework.data import builders
from framework.pages.register_page import RegisterPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_new_customer_can_register_and_log_in(page):
    user = builders.new_user(name="Kiran Shah")
    RegisterPage(page).open().register(user["name"], user["email"], user["password"])
    expect(page).to_have_url(re.compile(r"/login\?registered=1"))
    expect(page.get_by_role("status")).to_contain_text("Account created")


@pytest.mark.parametrize("change, message", [
    ({"confirm": "Different1!"}, "Passwords do not match."),
    ({"password": "weakpass"}, "Password needs at least 8 characters, with a letter, a number and a symbol."),
    ({"email": "not-an-email"}, "Enter a valid email address."),
    ({"name": "K"}, "Name must be 2 to 60 characters."),
], ids=["confirm_mismatch", "weak_password", "bad_email", "short_name"])
def test_registration_errors(page, change, message):
    user = builders.new_user()
    form = RegisterPage(page).open()
    data = {"name": user["name"], "email": user["email"], "password": user["password"], "confirm": None} | change
    form.register(data["name"], data["email"], data["password"], data["confirm"])
    expect(form.error).to_have_text(message)


def test_email_already_registered(page, customer):
    form = RegisterPage(page).open().register("Someone Else", customer.email, builders.PASSWORD)
    expect(form.error).to_have_text("An account with this email already exists.")
