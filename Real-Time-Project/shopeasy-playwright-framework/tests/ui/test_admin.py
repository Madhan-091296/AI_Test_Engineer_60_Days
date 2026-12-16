"""REQ-ADMIN in the browser: product management in a dialog, order status, and who may open the page."""
import pytest
from playwright.sync_api import Browser, expect

from framework.api.client import ok
from framework.data import builders
from framework.pages.admin_page import AdminPage
from framework.pages.order_page import OrderPage
from framework.pages.products_page import ProductsPage

pytestmark = pytest.mark.ui


def test_admin_adds_a_product_that_customers_can_find(admin_page, admin_api, browser: Browser, base_url):
    name = builders.unique("Yoga Mat")
    admin = AdminPage(admin_page).open().add_product({"name": name, "category": "Home", "price": 899, "stock": 15})
    expect(admin.message).to_have_text(f"{name} saved.")
    expect(admin.product_row(name)).to_contain_text("Rs 899.00")
    shopper = browser.new_context(base_url=base_url).new_page()         # a second person, at the same time
    expect(ProductsPage(shopper).open().search(name).names).to_have_text([name])
    shopper.context.close()
    product_id = next(p["id"] for p in ok(admin_api.products.list(q=name))["items"])
    admin_api.products.delete(product_id)                                # clean up


def test_admin_sees_validation_errors(admin_page):
    admin = AdminPage(admin_page).open().add_product({"name": builders.unique("Broken"), "price": -5, "stock": 1})
    expect(admin.form_error).to_have_text("Price must be a number greater than 0.")
    expect(admin.dialog).to_be_visible()                                  # the dialog stays open to fix it


def test_admin_deletes_a_product(admin_page, admin_api):
    product = ok(admin_api.products.create(builders.product()))
    admin = AdminPage(admin_page).open()
    expect(admin.product_row(product["name"])).to_be_visible()
    admin.delete_product(product["name"])
    expect(admin.message).to_have_text(f"{product['name']} deleted.")
    expect(admin.product_row(product["name"])).to_have_count(0)


def test_admin_ships_an_order_and_the_customer_sees_it(admin_page, customer, product_factory, browser, base_url):
    ok(customer.api.cart.add(product_factory()["id"]))
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    admin = AdminPage(admin_page).open().advance_order(number)
    expect(admin.message).to_have_text(f"{number} is now Shipped.")
    context = browser.new_context(base_url=base_url)
    context.add_cookies([{"name": "session", "value": customer.token, "url": base_url}])
    order = OrderPage(context.new_page()).open_number(number)
    expect(order.status).to_have_text("Shipped")
    expect(order.cancel_button).to_be_hidden()
    context.close()


@pytest.mark.security
def test_customers_cannot_open_the_admin_page(customer_page):
    admin = AdminPage(customer_page).open()
    expect(admin.forbidden).to_have_text("You do not have permission to open this page.")
    expect(admin.header.admin_link).to_be_hidden()
