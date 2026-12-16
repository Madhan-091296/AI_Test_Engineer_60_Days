"""REQ-CAT in the browser: list, search, filter, sort, paging, stock labels, loading and error states."""
import json

import pytest
from playwright.sync_api import expect

from framework.pages.products_page import ProductsPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_first_page_shows_eight_products(page):
    products = ProductsPage(page).open()
    expect(products.cards).to_have_count(8)
    expect(products.page_info).to_have_text("Page 1 of 2")


def test_next_page(page):
    products = ProductsPage(page).open()
    first_page = products.product_names()
    products.next_button.click()
    products.wait_for_results()
    expect(products.page_info).to_have_text("Page 2 of 2")
    expect(products.previous_button).to_be_enabled()
    assert not set(first_page) & set(products.product_names())


def test_search_finds_matching_products(page):
    products = ProductsPage(page).open().search("mouse")
    expect(products.names).to_have_text(["Wireless Mouse"])
    expect(products.result_count).to_have_text("1 product")


def test_search_with_no_results_shows_an_empty_state(page):
    products = ProductsPage(page).open().search("spaceship")
    expect(products.empty_state).to_be_visible()
    expect(products.cards).to_have_count(0)


def test_filter_by_category(page):
    products = ProductsPage(page).open().filter_by("Books")
    expect(products.cards).to_have_count(3)
    expect(products.result_count).to_have_text("3 products")


@pytest.mark.parametrize("label, reverse", [("Price (low to high)", False), ("Price (high to low)", True)])
def test_sort_by_price(page, label, reverse):
    products = ProductsPage(page).open().sort_by(label)
    expect(products.sort).to_have_value(ProductsPage.SORTS[label])
    prices = products.product_prices()
    assert prices == sorted(prices, reverse=reverse), prices


def test_search_is_kept_in_the_address(page):
    products = ProductsPage(page).open().search("lamp")
    page.reload()                                         # the URL holds the search, so reload keeps it
    products.wait_for_results()
    expect(products.search_box).to_have_value("lamp")
    expect(products.names).to_have_text(["Desk Lamp"])


def test_out_of_stock_cannot_be_added(page):
    products = ProductsPage(page).open().search("charger")
    card = products.card("USB-C Charger 65W")
    expect(card.get_by_test_id("product-stock")).to_have_text("Out of stock")
    expect(card.get_by_role("button", name="Add to cart")).to_be_disabled()


def test_low_stock_label(page, product_factory):
    product = product_factory(stock=3)
    products = ProductsPage(page).open().search(product["name"])
    expect(products.card(product["name"]).get_by_test_id("product-stock")).to_have_text("Only 3 left")


def test_loading_message_while_products_load(page):
    def slow(route):
        page.wait_for_timeout(1500)                       # a slow server, made on purpose
        route.continue_()
    page.route("**/api/products?*", slow)
    products = ProductsPage(page)
    page.goto("/products")
    expect(products.loading).to_be_visible()
    expect(products.loading).to_be_hidden()
    expect(products.cards).to_have_count(8)


def test_server_error_shows_a_message_and_retry_works(page):
    page.route("**/api/products?*", lambda route: route.fulfill(status=500, body="{}"))
    products = ProductsPage(page)
    page.goto("/products")
    expect(products.load_error).to_be_visible()
    page.unroute("**/api/products?*")                     # the server recovers...
    products.retry_button.click()                         # ...and the user retries
    expect(products.cards).to_have_count(8)


def test_page_shows_what_the_api_returns(page):
    """Mock the API with our own data: the page must show exactly that."""
    fake = {"items": [{"id": 99, "name": "Mocked Kettle", "category": "Home", "price": 1234.5, "stock": 2,
                       "in_stock": True, "description": "", "final_sale": True}],
            "total": 1, "page": 1, "pages": 1, "page_size": 8}
    page.route("**/api/products?*", lambda route: route.fulfill(json=fake))
    products = ProductsPage(page)
    page.goto("/products")
    card = products.card("Mocked Kettle")
    expect(card.get_by_test_id("product-price")).to_have_text("Rs 1,234.50")
    expect(card.get_by_test_id("product-stock")).to_have_text("Only 2 left")
    expect(card).to_contain_text("Final Sale")


def test_product_name_with_html_is_shown_as_text(page):
    """Security: a name like <img onerror=...> must be displayed, never run (XSS)."""
    evil = "<img src=x onerror=alert(1)>"
    fake = {"items": [{"id": 98, "name": evil, "category": "Home", "price": 10, "stock": 1, "in_stock": True,
                       "description": "", "final_sale": False}], "total": 1, "page": 1, "pages": 1, "page_size": 8}
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    page.route("**/api/products?*", lambda route: route.fulfill(body=json.dumps(fake), content_type="application/json"))
    page.goto("/products")
    expect(ProductsPage(page).names).to_have_text([evil])
    assert dialogs == []
