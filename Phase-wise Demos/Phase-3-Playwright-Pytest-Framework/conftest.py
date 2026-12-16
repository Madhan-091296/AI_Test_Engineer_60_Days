"""Shared fixtures and hooks (Days 19-20).

pytest-playwright already gives every test a fresh `page` (in its own browser context) and closes it
afterwards, so this file only adds what is specific to this project.
"""
import base64

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from utils.config_reader import get_config


@pytest.fixture(scope="session")
def config():
    return get_config()


@pytest.fixture(scope="session")
def base_url(config):
    """pytest-playwright gives this to every context, so page.goto("/cart.html") works."""
    return config["base_url"]


@pytest.fixture(scope="session", autouse=True)
def use_data_test_attribute(playwright, config):
    """Sauce Demo uses data-test, not Playwright's default data-testid."""
    playwright.selectors.set_test_id_attribute("data-test")
    expect.set_options(timeout=config["timeout_ms"])      # how long expect() keeps retrying


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1366, "height": 900}}


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def inventory(login_page, config):
    """Already logged in as standard_user."""
    return login_page.login(config["users"]["standard"], config["password"])


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On failure, embed a screenshot in the HTML report (pytest --html=reports/report.html)."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html:
            png = item.funcargs["page"].screenshot(full_page=True)
            extras = getattr(report, "extras", [])
            extras.append(pytest_html.extras.image(base64.b64encode(png).decode(), "Screenshot"))
            report.extras = extras
