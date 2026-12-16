"""What every page shares: the Playwright page, the header, a logger and open().
No wait helpers: Playwright waits before every action and expect() retries."""
from playwright.sync_api import Page

from pages.components import Header
from utils.logger import get_logger


class BasePage:
    PATH = "/"

    def __init__(self, page: Page):
        self.page = page
        self.header = Header(page)
        self.toast = page.get_by_test_id("toast")
        self.log = get_logger(type(self).__name__)

    def open(self):
        self.log.info("open %s", self.PATH)
        self.page.goto(self.PATH)
        return self
