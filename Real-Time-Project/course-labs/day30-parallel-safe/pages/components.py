"""The header is on every page: a component, written once."""
from playwright.sync_api import Page


class Header:
    def __init__(self, page: Page):
        self.page = page
        self.cart_link = page.get_by_test_id("cart-link")
        self.cart_badge = page.get_by_test_id("cart-badge")
        self.user_name = page.get_by_test_id("user-name")
        self.logout_button = page.get_by_role("button", name="Log out")

    def open_cart(self):
        from pages.cart_page import CartPage
        self.cart_link.click()
        return CartPage(self.page)
