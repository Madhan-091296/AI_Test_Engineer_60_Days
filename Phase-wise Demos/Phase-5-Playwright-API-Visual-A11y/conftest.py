"""Shared fixtures for the browser tests (Days 27-29)."""
import pytest
from playwright.sync_api import Page, expect

SAUCE = "https://www.saucedemo.com"


def pytest_addoption(parser):
    parser.addoption("--update-snapshots", action="store_true",
                     help="visual tests: save new baselines instead of comparing (Day 28)")


@pytest.fixture(scope="session", autouse=True)
def use_data_test_attribute(playwright):
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture
def login(page: Page):
    """login("visual_user") logs in through the UI and waits for the product list.
    timeout: raise it only for users that are slow on purpose (Day 18: timeouts per step)."""
    def _login(user: str = "standard_user", timeout: float = 5_000) -> Page:
        page.goto(SAUCE)
        page.get_by_placeholder("Username").fill(user)
        page.get_by_placeholder("Password").fill("secret_sauce")
        page.get_by_role("button", name="Login").click()
        expect(page.get_by_test_id("inventory-item")).to_have_count(6, timeout=timeout)
        return page
    return _login
