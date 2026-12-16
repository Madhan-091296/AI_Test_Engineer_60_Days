from framework.pages.base_page import BasePage


class OrdersPage(BasePage):
    PATH = "/orders"

    def __init__(self, page):
        super().__init__(page)
        self.table = page.get_by_test_id("orders-table")
        self.rows = self.table.locator("tbody tr")
        self.no_orders = page.get_by_test_id("no-orders")
        self.export_link = page.get_by_test_id("export-orders")

    def row(self, number: str):
        return self.rows.filter(has=self.page.get_by_role("link", name=number))
