"""What every page shares (Day 20): the Playwright page, a logger and how to open itself.

There are no wait helpers here: Playwright waits before every action and expect() retries,
so a Playwright BasePage stays small.
"""
from playwright.sync_api import Page

from utils.config_reader import get_config
from utils.logger import get_logger


class BasePage:
    PATH = "/"          # each page sets its own path; goto() adds it to the base URL

    def __init__(self, page: Page):
        self.page = page
        self.config = get_config()
        self.log = get_logger(type(self).__name__)

    def open(self):
        self.log.info("open %s", self.PATH)
        self.page.goto(self.PATH)
        return self
