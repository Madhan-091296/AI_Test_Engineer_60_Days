from pages.base_page import BasePage
from pages.checkout_page import CheckoutPage


class CartPage(BasePage):
    PATH = "/cart.html"

    def __init__(self, page):
        super().__init__(page)
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.checkout_button = page.get_by_role("button", name="Checkout")

    def checkout(self) -> CheckoutPage:
        self.checkout_button.click()
        return CheckoutPage(self.page)
