from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "/cart"

    def __init__(self, page):
        super().__init__(page)
        self.rows = page.get_by_test_id("cart-row")
        self.empty = page.get_by_test_id("cart-empty")
        self.coupon = page.get_by_label("Coupon code")
        self.coupon_message = page.get_by_test_id("coupon-message")
        self.express = page.get_by_label("Express")
        self.discount = page.get_by_test_id("summary-discount")
        self.delivery = page.get_by_test_id("summary-delivery")
        self.total = page.get_by_test_id("summary-total")
        self.checkout_link = page.get_by_role("link", name="Proceed to checkout")

    def apply_coupon(self, code: str):
        self.coupon.fill(code)
        self.page.get_by_role("button", name="Apply").click()
        return self

    def remove(self, name: str):
        self.page.once("dialog", lambda dialog: dialog.accept())     # "Remove X from your cart?"
        self.page.get_by_role("button", name=f"Remove {name}").click()
        return self

    def checkout(self):
        from pages.checkout_page import CheckoutPage
        self.checkout_link.click()
        return CheckoutPage(self.page)
