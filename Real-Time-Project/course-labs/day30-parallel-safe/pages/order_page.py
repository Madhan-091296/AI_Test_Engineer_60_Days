from pages.base_page import BasePage


class OrderPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.confirmation = page.get_by_test_id("order-confirmation")
        self.number = page.get_by_test_id("order-number")
        self.status = page.get_by_test_id("order-status")
        self.total = page.get_by_test_id("order-total")
