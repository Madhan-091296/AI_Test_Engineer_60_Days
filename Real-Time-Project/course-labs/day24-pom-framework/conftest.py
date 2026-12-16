"""Day 24: fixtures for the page-object framework. ShopEasy must be running (see config/config.json)."""
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils.config_reader import get_config


@pytest.fixture(scope="session")
def config():
    return get_config()


@pytest.fixture(scope="session")
def base_url(config):
    return config["base_url"]


@pytest.fixture(scope="session", autouse=True)
def settings(config):
    expect.set_options(timeout=config["timeout_ms"])


@pytest.fixture(autouse=True)
def fresh_data(playwright, base_url):
    """Seed data before every test (simple; Day 30 replaces this with data per test)."""
    request = playwright.request.new_context(base_url=base_url)
    assert request.post("/api/test/reset").ok
    request.dispose()


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def products(login_page, config) -> ProductsPage:
    """Logged in as the customer, on the products page."""
    customer = config["customer"]
    return login_page.login(customer["email"], customer["password"]).wait_for_results()
