"""Playwright page objects for Sauce Demo (Days 23-25).
Locators are lazy, so they are safe to create in __init__; Playwright auto-waits before every action."""
from playwright.sync_api import Page

BASE_URL = "https://www.saucedemo.com"


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.get_by_placeholder("Username")
        self.password = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.error = page.get_by_test_id("error")

    def open(self) -> "LoginPage":
        self.page.goto(BASE_URL)
        return self

    def login(self, username: str, password: str) -> "InventoryPage":
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()
        return InventoryPage(self.page)


class InventoryPage:
    SORT_VALUES = {"Name (A to Z)": "az", "Name (Z to A)": "za",
                   "Price (low to high)": "lohi", "Price (high to low)": "hilo"}

    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator(".title")
        self.items = page.locator(".inventory_item")
        self.names = page.locator(".inventory_item_name")
        self.prices = page.locator(".inventory_item_price")
        self.sort = page.locator(".product_sort_container")
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.cart_link = page.locator(".shopping_cart_link")

    def open(self) -> "InventoryPage":
        self.page.goto(BASE_URL + "/inventory.html")
        return self

    def card(self, product: str):
        return self.items.filter(has_text=product)

    def add_to_cart(self, product: str) -> "InventoryPage":
        self.card(product).get_by_role("button", name="Add to cart").click()
        return self

    def remove(self, product: str) -> "InventoryPage":
        self.card(product).get_by_role("button", name="Remove").click()
        return self

    def sort_by(self, label: str) -> "InventoryPage":
        self.sort.select_option(self.SORT_VALUES[label])
        return self

    def price_values(self) -> list[float]:
        return [float(t.replace("$", "")) for t in self.prices.all_inner_texts()]

    def open_cart(self) -> "CartPage":
        self.cart_link.click()
        return CartPage(self.page)


class CartPage:
    def __init__(self, page: Page):
        self.page = page
        self.item_names = page.locator(".cart_item .inventory_item_name")
        self.checkout_button = page.get_by_role("button", name="Checkout")

    def checkout(self) -> "CheckoutPage":
        self.checkout_button.click()
        return CheckoutPage(self.page)


class CheckoutPage:
    def __init__(self, page: Page):
        self.page = page
        self.first_name = page.get_by_placeholder("First Name")
        self.last_name = page.get_by_placeholder("Last Name")
        self.postal_code = page.get_by_placeholder("Zip/Postal Code")
        self.continue_button = page.get_by_role("button", name="Continue")
        self.error = page.get_by_test_id("error")
        self.item_total = page.locator(".summary_subtotal_label")
        self.tax = page.locator(".summary_tax_label")
        self.total = page.locator(".summary_total_label")
        self.finish_button = page.get_by_role("button", name="Finish")
        self.complete_header = page.locator(".complete-header")

    def fill_details(self, first: str, last: str, postal: str) -> "CheckoutPage":
        self.first_name.fill(first)
        self.last_name.fill(last)
        self.postal_code.fill(postal)
        self.continue_button.click()
        return self

    def finish(self) -> "CheckoutPage":
        self.finish_button.click()
        return self
