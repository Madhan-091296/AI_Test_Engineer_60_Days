"""Fixtures shared by every test. Read this file top to bottom: it is the map of the framework.

    app_url          ShopEasy for this run (started by the framework, or BASE_URL)
    api / admin_api  the REST API, anonymous or as the admin
    customer         a brand-new customer for one test, logged in through the API
    customer_page    a browser page already logged in as that customer
    admin_page       a browser page already logged in as the admin (saved storage state)
    product_factory  creates products for a test and deletes them afterwards
"""
import base64
import json

import allure
import pytest
from playwright.sync_api import expect

from config.settings import SETTINGS
from framework.api.client import ShopEasyApi, ok
from framework.data import builders
from framework.data.users import Customer
from framework.pages.login_page import LoginPage
from framework.utils.app_server import AppServer


def pytest_addoption(parser):
    parser.addoption("--bugs-mode", action="store_true",
                     help="start ShopEasy with its deliberate bugs switched on (bug-hunt practice)")
    parser.addoption("--update-snapshots", action="store_true", help="save new visual baselines")


# ---------------------------------------------------------------- the application under test
@pytest.fixture(scope="session")
def app_url(request) -> str:
    if not SETTINGS.start_app:
        return SETTINGS.base_url
    server = AppServer(SETTINGS.app_dir, bugs=request.config.getoption("--bugs-mode")).start()
    request.addfinalizer(server.stop)          # every xdist worker starts and stops its own app
    return server.url


@pytest.fixture(scope="session")
def base_url(app_url) -> str:
    """pytest-playwright passes this to every browser context, so page.goto("/cart") works."""
    return app_url


@pytest.fixture(scope="session", autouse=True)
def playwright_settings(playwright):
    playwright.selectors.set_test_id_attribute("data-testid")
    expect.set_options(timeout=SETTINGS.expect_timeout_ms)


# ---------------------------------------------------------------- API
@pytest.fixture(scope="session")
def api_context(playwright, app_url):
    context = playwright.request.new_context(base_url=app_url, extra_http_headers={"Accept": "application/json"},
                                             timeout=15_000)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def api(api_context) -> ShopEasyApi:
    return ShopEasyApi(api_context)


@pytest.fixture(scope="session")
def admin_api(api) -> ShopEasyApi:
    token = ok(api.auth.login(SETTINGS.admin_email, SETTINGS.admin_password))["token"]
    return api.with_token(token)


@pytest.fixture
def customer(api) -> Customer:
    """A brand-new customer for this test only: no shared accounts, so tests never disturb each other."""
    user = builders.new_user()
    ok(api.auth.register(**user))
    token = ok(api.auth.login(user["email"], user["password"]))["token"]
    return Customer(user["name"], user["email"], user["password"], token, api.with_token(token))


@pytest.fixture
def product_factory(admin_api):
    """make(stock=2, price=6000) creates a product just for this test; it is deleted afterwards."""
    created = []

    def make(**overrides) -> dict:
        product = ok(admin_api.products.create(builders.product(**overrides)))
        created.append(product["id"])
        return product

    yield make
    for product_id in created:
        admin_api.products.delete(product_id)


# ---------------------------------------------------------------- logged-in browser pages
@pytest.fixture
def customer_page(page, customer, app_url):
    """The UI logs in with a session cookie; we put the API token there instead of typing in the form."""
    page.context.add_cookies([{"name": "session", "value": customer.token, "url": app_url}])
    return page


@pytest.fixture(scope="session")
def admin_state(browser, app_url, tmp_path_factory) -> str:
    """Log in as admin ONCE through the real login form and save the browser's storage state."""
    context = browser.new_context(base_url=app_url)
    page = context.new_page()
    products = LoginPage(page).open().login(SETTINGS.admin_email, SETTINGS.admin_password)
    # Wait for something the user sees. Waiting for the URL "**/products" was flaky: the list page adds
    # "?q=...&sort=..." to the address a moment later, so the pattern matched only when we were fast enough.
    expect(products.header.user_name).to_have_text("Hi, Store")
    path = tmp_path_factory.mktemp("auth") / "admin.json"
    context.storage_state(path=path)
    context.close()
    return str(path)


@pytest.fixture
def admin_page(page, admin_state):
    """Reuse the saved admin state in pytest-playwright's own page (so traces and screenshots still work)."""
    with open(admin_state, encoding="utf-8") as f:
        page.context.add_cookies(json.load(f)["cookies"])
    return page


# ---------------------------------------------------------------- quality guards and evidence
@pytest.fixture(autouse=True)
def no_javascript_errors(request):
    """Every UI test also fails if the page throws a JavaScript error. Opt out with @pytest.mark.allow_js_errors."""
    if "page" not in request.fixturenames:
        yield
        return
    page = request.getfixturevalue("page")
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    yield
    if errors and not request.node.get_closest_marker("allow_js_errors"):
        pytest.fail(f"JavaScript errors on the page: {errors}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On failure: attach a screenshot and the URL to Allure, and the screenshot to the HTML report."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    page = item.funcargs.get("page") or item.funcargs.get("customer_page") or item.funcargs.get("admin_page")
    if not page:
        return
    try:
        png = page.screenshot(full_page=True)
    except Exception:
        return
    allure.attach(png, name="screenshot", attachment_type=allure.attachment_type.PNG)
    allure.attach(page.url, name="url", attachment_type=allure.attachment_type.TEXT)
    html = item.config.pluginmanager.getplugin("html")
    if html:
        report.extras = getattr(report, "extras", []) + [html.extras.image(base64.b64encode(png).decode(), "Screenshot")]
