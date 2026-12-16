"""Day 23: shared fixtures for the ShopEasy suite. ShopEasy must be running on http://127.0.0.1:8000."""
import base64
import os

import pytest
from playwright.sync_api import Page, expect

PASSWORD = "Passw0rd!"


@pytest.fixture(scope="session")
def base_url():
    """pytest-playwright gives this address to every page, so page.goto("/login") works."""
    return os.getenv("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="session", autouse=True)
def assertion_timeout():
    expect.set_options(timeout=7_000)


@pytest.fixture(autouse=True)
def fresh_data(playwright, base_url):
    """Put ShopEasy back to its seed data before EVERY test, so no test depends on another.
    (Simple, but it means tests cannot run in parallel against one app: Day 30 shows the better way.)"""
    request = playwright.request.new_context(base_url=base_url)
    assert request.post("/api/test/reset").ok
    request.dispose()


@pytest.fixture
def logged_in(page: Page) -> Page:
    """A page already logged in as Asha, through the real login form."""
    page.goto("/login")
    page.get_by_label("Email").fill("asha@shopeasy.test")
    page.get_by_label("Password").fill(PASSWORD)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Asha")
    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """When a test fails, put a screenshot inside the HTML report (pytest --html=report.html)."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        html = item.config.pluginmanager.getplugin("html")
        if html:
            png = item.funcargs["page"].screenshot(full_page=True)
            report.extras = getattr(report, "extras", []) + [html.extras.image(base64.b64encode(png).decode(), "Screenshot")]
