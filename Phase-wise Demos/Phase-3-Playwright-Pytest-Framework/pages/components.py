"""A component is a part that appears on many pages (Day 20). Sauce Demo's header and side menu are on
every page after login, so they live here once instead of being copied into every page class."""
from playwright.sync_api import Page


class Header:
    def __init__(self, page: Page):
        self.page = page
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.menu_button = page.get_by_role("button", name="Open Menu")
        # the menu items are <a> tags without href, so they have no "link" role: use their test ids
        self.logout_link = page.get_by_test_id("logout-sidebar-link")
        self.reset_link = page.get_by_test_id("reset-sidebar-link")

    def cart_count(self) -> int:
        # the badge is removed from the page when the cart is empty
        return int(self.cart_badge.inner_text()) if self.cart_badge.count() else 0

    def logout(self):
        self.menu_button.click()
        self.logout_link.click()
