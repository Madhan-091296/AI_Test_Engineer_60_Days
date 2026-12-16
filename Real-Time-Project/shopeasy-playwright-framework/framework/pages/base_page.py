"""What every ShopEasy page shares: the Playwright page, the header, the toast message and open()."""
import allure
from playwright.sync_api import Page

from framework.pages.components.header import Header


class BasePage:
    PATH = "/"

    def __init__(self, page: Page):
        self.page = page
        self.header = Header(page)
        self.toast = page.get_by_test_id("toast")

    def open(self):
        with allure.step(f"Open {self.PATH}"):
            self.page.goto(self.PATH)
        return self
