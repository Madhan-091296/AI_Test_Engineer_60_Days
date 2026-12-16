import re

import pytest
from playwright.sync_api import Page, expect

PASSWORD = "Passw0rd!"


@pytest.mark.smoke
def test_valid_login(logged_in: Page):
    expect(logged_in).to_have_url(re.compile(r"/products"))


@pytest.mark.regression
@pytest.mark.parametrize("email, password, message", [
    ("asha@shopeasy.test", "wrong", "Email or password is incorrect."),
    ("nobody@shopeasy.test", PASSWORD, "Email or password is incorrect."),
    ("locked@shopeasy.test", PASSWORD, "Your account is locked. Contact support."),
], ids=["wrong_password", "unknown_email", "locked_account"])
def test_login_errors(page: Page, email, password, message):
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("login-error")).to_have_text(message)


@pytest.mark.regression
def test_protected_page_sends_you_to_login(page: Page):
    page.goto("/cart")
    expect(page).to_have_url(re.compile(r"/login\?next=/cart"))
