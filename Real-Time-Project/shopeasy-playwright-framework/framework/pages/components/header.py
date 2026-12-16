"""The site header is on every page: a component, written once."""
from playwright.sync_api import Page


class Header:
    def __init__(self, page: Page):
        self.page = page
        self.cart_link = page.get_by_test_id("cart-link")
        self.cart_badge = page.get_by_test_id("cart-badge")
        self.user_name = page.get_by_test_id("user-name")
        self.login_link = page.get_by_role("link", name="Log in")
        self.logout_button = page.get_by_role("button", name="Log out")
        self.admin_link = page.get_by_role("link", name="Admin")
        self.menu_button = page.get_by_role("button", name="Menu")      # only visible on small screens

    def open_cart(self):
        from framework.pages.cart_page import CartPage
        self.cart_link.click()
        return CartPage(self.page)

    def logout(self):
        from framework.pages.login_page import LoginPage
        if self.menu_button.is_visible():
            self.menu_button.click()
        self.logout_button.click()
        return LoginPage(self.page)
