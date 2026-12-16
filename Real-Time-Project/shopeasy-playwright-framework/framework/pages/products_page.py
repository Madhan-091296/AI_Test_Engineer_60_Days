import re

import allure
from playwright.sync_api import expect

from framework.pages.base_page import BasePage
from framework.utils.money import parse_rs


class ProductsPage(BasePage):
    PATH = "/products"
    SORTS = {"Name (A to Z)": "name_asc", "Name (Z to A)": "name_desc",
             "Price (low to high)": "price_asc", "Price (high to low)": "price_desc"}

    def __init__(self, page):
        super().__init__(page)
        self.search_box = page.get_by_label("Search products")
        self.category = page.get_by_label("Category")
        self.sort = page.get_by_label("Sort by")
        self.search_button = page.get_by_role("button", name="Search")
        self.cards = page.get_by_test_id("product-card")
        self.names = page.get_by_test_id("product-name")
        self.prices = page.get_by_test_id("product-price")
        self.result_count = page.get_by_test_id("result-count")
        self.loading = page.get_by_test_id("loading")
        self.empty_state = page.get_by_test_id("empty-state")
        self.load_error = page.get_by_test_id("load-error")
        self.retry_button = page.get_by_role("button", name="Try again")
        self.page_info = page.get_by_test_id("page-info")
        self.next_button = page.get_by_role("button", name="Next")
        self.previous_button = page.get_by_role("button", name="Previous")

    def open(self):
        super().open()
        self.wait_for_results()
        return self

    def wait_for_results(self):
        """The list loads through the API after the page opens: wait until the spinner is gone AND the
        result line ("12 products") is shown, so we never read a list that is still being drawn."""
        expect(self.loading).to_be_hidden()
        expect(self.result_count).to_have_text(re.compile(r"^\d+ products?$"))
        return self

    def search(self, text: str):
        with allure.step(f"Search for {text!r}"):
            self.search_box.fill(text)
            self.search_button.click()
        return self.wait_for_results()

    def filter_by(self, category: str):
        self.category.select_option(category)
        return self.wait_for_results()

    def sort_by(self, label: str):
        self.sort.select_option(label=label)
        return self.wait_for_results()

    def card(self, product_name: str):
        return self.cards.filter(has=self.page.get_by_role("heading", name=product_name, exact=True))

    def add_to_cart(self, product_name: str):
        with allure.step(f"Add {product_name} to the cart"):
            self.card(product_name).get_by_role("button", name="Add to cart").click()
        return self

    def open_product(self, product_name: str):
        from framework.pages.product_page import ProductPage
        self.card(product_name).get_by_role("link").click()
        return ProductPage(self.page)

    def product_names(self) -> list[str]:
        return self.names.all_inner_texts()

    def product_prices(self) -> list[float]:
        return [parse_rs(t) for t in self.prices.all_inner_texts()]
