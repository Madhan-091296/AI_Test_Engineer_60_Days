import allure

from framework.pages.base_page import BasePage


class CheckoutPage(BasePage):
    PATH = "/checkout"
    LABELS = {"full_name": "Full name", "phone": "Mobile number", "address": "Address", "city": "City",
              "pin": "PIN code"}
    METHODS = {"upi": "UPI", "card": "Credit or debit card", "netbanking": "Net banking", "cod": "Cash on delivery"}

    def __init__(self, page):
        super().__init__(page)
        self.state = page.get_by_label("State")
        self.place_order_button = page.get_by_role("button", name="Place order")
        self.total = page.locator("#checkout-total")
        self.general_error = page.get_by_test_id("checkout-error")

    def error(self, field: str):
        return self.page.get_by_test_id(f"error-{field}")

    def fill_address(self, details: dict):
        with allure.step("Fill the delivery address"):
            for field, label in self.LABELS.items():
                self.page.get_by_label(label, exact=True).fill(details.get(field, ""))
            if details.get("state"):
                self.state.select_option(details["state"])
        return self

    def choose_payment(self, payment: dict):
        method = payment["payment_method"]
        with allure.step(f"Pay with {self.METHODS[method]}"):
            # a radio button by role: get_by_label("UPI") would also match the "UPI ID" box (strict mode)
            self.page.get_by_role("radio", name=self.METHODS[method]).check()
            if method == "upi":
                self.page.get_by_label("UPI ID").fill(payment.get("upi_id", ""))
            elif method == "card":
                self.page.get_by_label("Card number").fill(payment.get("card_number", ""))
                self.page.get_by_label("Expiry (MM/YY)").fill(payment.get("card_expiry", ""))
                self.page.get_by_label("CVV").fill(payment.get("card_cvv", ""))
            elif method == "netbanking" and payment.get("bank"):
                self.page.get_by_label("Bank", exact=True).select_option(payment["bank"])   # not "Net banking"
        return self

    def place_order(self):
        self.place_order_button.click()
        from framework.pages.order_page import OrderPage
        return OrderPage(self.page)
