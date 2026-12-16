import allure

from framework.pages.base_page import BasePage
from framework.utils.money import parse_rs


class CartPage(BasePage):
    PATH = "/cart"

    def __init__(self, page):
        super().__init__(page)
        self.rows = page.get_by_test_id("cart-row")
        self.empty = page.get_by_test_id("cart-empty")
        self.coupon_input = page.get_by_label("Coupon code")
        self.apply_button = page.get_by_role("button", name="Apply")
        self.coupon_message = page.get_by_test_id("coupon-message")
        self.coupon_applied = page.get_by_test_id("coupon-applied")
        self.remove_coupon_button = page.get_by_role("button", name="Remove coupon")
        self.standard = page.get_by_label("Standard")
        self.express = page.get_by_label("Express")
        self.subtotal = page.get_by_test_id("summary-subtotal")
        self.discount = page.get_by_test_id("summary-discount")
        self.delivery = page.get_by_test_id("summary-delivery")
        self.total = page.get_by_test_id("summary-total")
        self.checkout_button = page.get_by_role("link", name="Proceed to checkout")

    def row(self, product_name: str):
        return self.rows.filter(has=self.page.get_by_role("link", name=product_name, exact=True))

    def set_quantity(self, product_name: str, quantity: int):
        with allure.step(f"Set {product_name} quantity to {quantity}"):
            self.page.get_by_label(f"Quantity for {product_name}").select_option(str(quantity))
        return self

    def remove(self, product_name: str, confirm: bool = True):
        """The page asks 'Remove X from your cart?' in a browser dialog; answer it."""
        self.page.once("dialog", lambda d: d.accept() if confirm else d.dismiss())
        self.page.get_by_role("button", name=f"Remove {product_name}").click()
        return self

    def apply_coupon(self, code: str):
        with allure.step(f"Apply coupon {code}"):
            self.coupon_input.fill(code)
            self.apply_button.click()
        return self

    def choose_express(self):
        self.express.check()
        return self

    def totals(self) -> dict[str, float]:
        return {name: parse_rs(loc.inner_text()) for name, loc in
                {"subtotal": self.subtotal, "discount": self.discount, "delivery": self.delivery,
                 "total": self.total}.items()}

    def checkout(self):
        from framework.pages.checkout_page import CheckoutPage
        self.checkout_button.click()
        return CheckoutPage(self.page)
