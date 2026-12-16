import re

from playwright.sync_api import expect

from pages.base_page import BasePage


class ProductsPage(BasePage):
    PATH = "/products"

    def __init__(self, page):
        super().__init__(page)
        self.search_box = page.get_by_label("Search products")
        self.search_button = page.get_by_role("button", name="Search")
        self.sort = page.get_by_label("Sort by")
        self.cards = page.get_by_test_id("product-card")
        self.names = page.get_by_test_id("product-name")
        self.prices = page.get_by_test_id("product-price")
        self.result_count = page.get_by_test_id("result-count")
        self.loading = page.get_by_test_id("loading")

    def open(self):
        super().open()
        return self.wait_for_results()

    def wait_for_results(self):
        expect(self.loading).to_be_hidden()
        expect(self.result_count).to_have_text(re.compile(r"^\d+ products?$"))
        return self

    def search(self, text: str):
        self.log.info("search %r", text)
        self.search_box.fill(text)
        self.search_button.click()
        return self.wait_for_results()

    def sort_by(self, label: str):
        self.sort.select_option(label=label)
        return self.wait_for_results()

    def card(self, name: str):
        return self.cards.filter(has=self.page.get_by_role("heading", name=name, exact=True))

    def add_to_cart(self, name: str):
        self.log.info("add %r", name)
        self.card(name).get_by_role("button", name="Add to cart").click()
        return self

    def price_values(self) -> list[float]:
        return [float(t.replace("Rs", "").replace(",", "")) for t in self.prices.all_inner_texts()]
