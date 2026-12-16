from pages.base_page import BasePage


class CheckoutPage(BasePage):
    PATH = "/checkout-step-one.html"

    def __init__(self, page):
        super().__init__(page)
        self.first_name = page.get_by_placeholder("First Name")
        self.last_name = page.get_by_placeholder("Last Name")
        self.postal_code = page.get_by_placeholder("Zip/Postal Code")
        self.continue_button = page.get_by_role("button", name="Continue")
        self.error = page.get_by_test_id("error")
        self.item_total = page.get_by_test_id("subtotal-label")
        self.tax = page.get_by_test_id("tax-label")
        self.total = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_role("button", name="Finish")
        self.complete_header = page.get_by_test_id("complete-header")

    def fill_details(self, first: str, last: str, postal: str) -> "CheckoutPage":
        self.first_name.fill(first)
        self.last_name.fill(last)
        self.postal_code.fill(postal)
        self.continue_button.click()
        return self

    def totals(self) -> dict[str, float]:
        """Read 'Item total: $39.98', 'Tax: $3.20', 'Total: $43.18' as numbers."""
        def money(locator):
            return float(locator.inner_text().split("$")[1])
        return {"item_total": money(self.item_total), "tax": money(self.tax), "total": money(self.total)}

    def finish(self) -> "CheckoutPage":
        self.finish_button.click()
        return self
