"""Login page. Locators are created once in __init__: Playwright locators are lazy, so they find the
element only when used, and again every time (no stale elements)."""
from pages.base_page import BasePage
from pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    PATH = "/"

    def __init__(self, page):
        super().__init__(page)
        self.username = page.get_by_placeholder("Username")
        self.password = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.error = page.get_by_test_id("error")      # data-test="error" (set in conftest.py)

    def login(self, username: str, password: str) -> InventoryPage:
        self.log.info("login as %r", username)
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()
        return InventoryPage(self.page)
