import allure

from framework.pages.base_page import BasePage


class AdminPage(BasePage):
    PATH = "/admin"

    def __init__(self, page):
        super().__init__(page)
        self.product_rows = page.get_by_test_id("admin-product-row")
        self.order_rows = page.get_by_test_id("admin-order-row")
        self.message = page.get_by_test_id("admin-message")
        self.add_product_button = page.get_by_role("button", name="Add product")
        self.dialog = page.get_by_role("dialog")
        self.form_error = page.get_by_test_id("product-error")
        self.forbidden = page.get_by_test_id("forbidden")

    def product_row(self, name: str):
        return self.product_rows.filter(has_text=name)

    def add_product(self, data: dict):
        with allure.step(f"Add product {data['name']}"):
            self.add_product_button.click()
            self._fill(data)
            self.dialog.get_by_role("button", name="Save product").click()
        return self

    def edit_product(self, name: str, changes: dict):
        self.page.get_by_role("button", name=f"Edit {name}").click()
        self._fill(changes)
        self.dialog.get_by_role("button", name="Save product").click()
        return self

    def delete_product(self, name: str):
        self.page.once("dialog", lambda d: d.accept())
        self.page.get_by_role("button", name=f"Delete {name}").click()
        return self

    def advance_order(self, number: str):
        row = self.order_rows.filter(has_text=number)
        row.get_by_role("button", name="Mark as").click()
        return self

    def _fill(self, data: dict):
        fields = {"name": "Name", "price": "Price (Rs)", "stock": "Stock", "description": "Description"}
        for key, label in fields.items():
            if key in data:
                self.dialog.get_by_label(label, exact=True).fill(str(data[key]))
        if "category" in data:
            self.dialog.get_by_label("Category").select_option(data["category"])
        if "final_sale" in data:
            self.dialog.get_by_label("Final Sale (no returns)").set_checked(bool(data["final_sale"]))
