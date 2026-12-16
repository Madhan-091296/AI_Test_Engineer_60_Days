from framework.pages.base_page import BasePage
from framework.utils.money import parse_rs


class OrderPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.confirmation = page.get_by_test_id("order-confirmation")
        self.number = page.get_by_test_id("order-number")
        self.status = page.get_by_test_id("order-status")
        self.items = page.get_by_test_id("order-items").locator("tbody tr")
        self.total = page.get_by_test_id("order-total")
        self.message = page.get_by_test_id("order-message")
        self.cancel_button = page.get_by_role("button", name="Cancel order")
        self.return_button = page.get_by_role("button", name="Request return")

    def open_number(self, number: str):
        self.page.goto(f"/orders/{number}")
        return self

    def cancel(self, confirm: bool = True):
        self.page.once("dialog", lambda d: d.accept() if confirm else d.dismiss())
        self.cancel_button.click()
        return self

    def request_return(self):
        self.page.once("dialog", lambda d: d.accept())
        self.return_button.click()
        return self

    def total_amount(self) -> float:
        return parse_rs(self.total.inner_text())
