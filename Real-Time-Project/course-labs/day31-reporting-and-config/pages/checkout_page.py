from pages.base_page import BasePage

ADDRESS = {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
           "pin": "560001", "state": "Karnataka"}
LABELS = {"full_name": "Full name", "phone": "Mobile number", "address": "Address", "city": "City", "pin": "PIN code"}


class CheckoutPage(BasePage):
    PATH = "/checkout"

    def __init__(self, page):
        super().__init__(page)
        self.state = page.get_by_label("State")
        self.upi_id = page.get_by_label("UPI ID")
        self.place_order_button = page.get_by_role("button", name="Place order")

    def error(self, field: str):
        return self.page.get_by_test_id(f"error-{field}")

    def fill_address(self, **changes):
        details = ADDRESS | changes                  # valid by default; change only what the test is about
        for field, label in LABELS.items():
            self.page.get_by_label(label, exact=True).fill(details[field])
        self.state.select_option(details["state"])
        return self

    def pay_with_upi(self, upi_id: str = "asha@okbank"):
        self.page.get_by_role("radio", name="UPI").check()
        self.upi_id.fill(upi_id)
        return self

    def place_order(self):
        self.place_order_button.click()
        from pages.order_page import OrderPage
        return OrderPage(self.page)
