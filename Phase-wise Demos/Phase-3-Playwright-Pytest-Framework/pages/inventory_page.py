"""Products page: business actions (add_to_cart, sort_by), and locators the tests can check with expect()."""
from pages.base_page import BasePage
from pages.components import Header


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    def __init__(self, page):
        super().__init__(page)
        self.header = Header(page)
        self.title = page.get_by_test_id("title")
        self.items = page.get_by_test_id("inventory-item")
        self.names = page.get_by_test_id("inventory-item-name")
        self.prices = page.get_by_test_id("inventory-item-price")
        self.sort = page.get_by_test_id("product-sort-container")

    def card(self, product: str):
        """The one product card that contains this product name."""
        return self.items.filter(has_text=product)

    def add_to_cart(self, product: str) -> "InventoryPage":
        self.log.info("add %r", product)
        self.card(product).get_by_role("button", name="Add to cart").click()
        return self

    def remove_from_cart(self, product: str) -> "InventoryPage":
        self.card(product).get_by_role("button", name="Remove").click()
        return self

    def sort_by(self, label: str) -> "InventoryPage":
        self.sort.select_option(label=label)          # choose by the visible text
        return self

    def product_names(self) -> list[str]:
        return self.names.all_inner_texts()

    def product_prices(self) -> list[float]:
        return [float(text.replace("$", "")) for text in self.prices.all_inner_texts()]

    def open_cart(self):
        from pages.cart_page import CartPage         # imported here to avoid a circular import
        self.header.cart_link.click()
        return CartPage(self.page)
