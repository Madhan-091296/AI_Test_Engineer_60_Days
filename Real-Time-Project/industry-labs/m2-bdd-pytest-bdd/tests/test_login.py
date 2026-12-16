"""Step definitions for features/login.feature."""
from playwright.sync_api import expect
from pytest_bdd import parsers, scenarios, then, when

from framework.pages.login_page import LoginPage

scenarios("login.feature")


@when("they log in with their password", target_fixture="login_page")
def log_in(page, customer):
    login = LoginPage(page).open()
    login.login(customer["email"], customer["password"])
    return login


@when(parsers.parse('they log in with the password "{password}"'), target_fixture="login_page")
def log_in_with(page, customer, password):
    login = LoginPage(page).open()
    login.login(customer["email"], password)
    return login


@when(parsers.parse('"{email}" logs in with the password "{password}"'), target_fixture="login_page")
def someone_logs_in(page, email, password):
    login = LoginPage(page).open()
    login.login(email, password)
    return login


@then(parsers.parse('the header greets them with "{greeting}"'))
def greeted(login_page, greeting):
    expect(login_page.header.user_name).to_have_text(greeting)


@then(parsers.parse('they see the login error "{message}"'))
def login_error(login_page, message):
    expect(login_page.error).to_have_text(message)
