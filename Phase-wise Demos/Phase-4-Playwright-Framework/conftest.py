"""Fixtures (Days 22-25): data-test ids, context options, saved login state, page-object shortcuts,
JavaScript error capture."""
import json
from pathlib import Path

import pytest
from playwright.sync_api import Browser

from pages.pages import InventoryPage, LoginPage

try:
    import allure                     # optional: pip install allure-pytest (Day 25)
except ImportError:
    allure = None

AUTH_FILE = Path(__file__).resolve().parent / "auth" / "standard_user.json"


@pytest.fixture(scope="session", autouse=True)
def use_data_test_attribute(playwright):
    """Sauce Demo uses data-test, not Playwright's default data-testid."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1366, "height": 900},
            "locale": "en-IN", "timezone_id": "Asia/Kolkata"}


@pytest.fixture(scope="session")
def auth_state(browser: Browser) -> str:
    """Log in once per test run through the UI and save cookies + storage (Day 24)."""
    AUTH_FILE.parent.mkdir(exist_ok=True)
    context = browser.new_context()
    page = context.new_page()
    LoginPage(page).open().login("standard_user", "secret_sauce")
    page.wait_for_url("**/inventory.html")
    context.storage_state(path=str(AUTH_FILE))
    context.close()
    return str(AUTH_FILE)


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def inventory(page, auth_state) -> InventoryPage:
    """Starts already logged in (saved cookies), without a UI login per test.
    Uses pytest-playwright's own page, so tracing, screenshots and video still work."""
    cookies = json.loads(Path(auth_state).read_text(encoding="utf-8"))["cookies"]
    page.context.add_cookies(cookies)
    return InventoryPage(page).open()



@pytest.fixture
def page_errors(page) -> list[str]:
    """Collect uncaught JavaScript errors on the page (Day 22). Tests assert the list is empty."""
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    return errors


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Day 25: when a test fails, attach a full-page screenshot to the Allure report."""
    outcome = yield
    report = outcome.get_result()
    if allure and report.when == "call" and report.failed and "page" in item.funcargs:
        page = item.funcargs["page"]
        allure.attach(page.screenshot(full_page=True), name="screenshot on failure",
                      attachment_type=allure.attachment_type.PNG)
        allure.attach(page.url, name="url", attachment_type=allure.attachment_type.TEXT)
