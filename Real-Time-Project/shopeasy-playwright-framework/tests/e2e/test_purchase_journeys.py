"""End-to-end journeys: what a real customer does, start to finish, checked in the UI and in the API."""
import re

import pytest
from playwright.sync_api import expect

from framework.api.client import ok
from framework.data import builders
from framework.pages.checkout_page import CheckoutPage
from framework.pages.login_page import LoginPage
from framework.pages.order_page import OrderPage
from framework.pages.orders_page import OrdersPage

pytestmark = pytest.mark.e2e


@pytest.mark.smoke
def test_first_purchase_with_coupon_and_express_delivery(page, customer, admin_api):
    """The most important journey, entirely through the UI, like a real first-time customer."""
    products = LoginPage(page).open().login(customer.email, customer.password).wait_for_results()
    products.search("headphones").add_to_cart("Noise Cancelling Headphones")
    expect(products.header.cart_badge).to_have_text("1")

    cart = products.header.open_cart()
    cart.apply_coupon("FIRST10").choose_express()
    expect(cart.total).to_have_text("Rs 7,948.00")                # 7,999 - 200 (capped) + 149

    order = cart.checkout().fill_address(builders.address()).choose_payment(builders.card()).place_order()
    expect(order.confirmation).to_be_visible()
    number = order.number.inner_text()

    saved = ok(customer.api.orders.get(number))                    # the database agrees with the screen
    assert (saved["subtotal"], saved["discount"], saved["delivery_fee"], saved["total"]) == (7999, 200, 149, 7948)
    assert saved["payment_method"] == "card" and saved["coupon"] == "FIRST10"

    ok(admin_api.orders.set_status(number, "Shipped"))             # the warehouse ships it
    orders = OrdersPage(page).open()
    expect(orders.row(number).get_by_test_id("order-status")).to_have_text("Shipped")


def test_api_setup_then_ui_checkout(customer, customer_page, product_factory):
    """Hybrid: build the cart through the API in milliseconds, test only the checkout in the browser."""
    kettle = product_factory(name=builders.unique("Kettle"), price=1800.0, stock=4)
    ok(customer.api.cart.add(kettle["id"], 2))
    order = CheckoutPage(customer_page).open().fill_address(builders.address(city="Pune", state="Maharashtra",
                                                                            pin="411001")) \
        .choose_payment(builders.netbanking("ICICI Bank")).place_order()
    expect(order.total).to_have_text("Rs 3,600.00")
    expect(order.page.get_by_text("Pune, Maharashtra 411001")).to_be_visible()
    assert ok(customer.api.products.get(kettle["id"]))["stock"] == 2


def test_cancel_and_stock_comes_back(customer, customer_page, product_factory):
    lamp = product_factory(stock=5)
    ok(customer.api.cart.add(lamp["id"], 5))
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    assert ok(customer.api.products.get(lamp["id"]))["in_stock"] is False
    OrderPage(customer_page).open_number(number).cancel()
    expect(OrderPage(customer_page).status).to_have_text("Cancelled")
    assert ok(customer.api.products.get(lamp["id"]))["stock"] == 5


@pytest.mark.security
def test_another_customers_order_page_is_not_found(customer, product_factory, page, api):
    ok(customer.api.cart.add(product_factory()["id"]))
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    other = builders.new_user()
    ok(api.auth.register(**other))
    LoginPage(page).open().login(other["email"], other["password"])
    expect(page).to_have_url(re.compile(r"/products"))
    page.goto(f"/orders/{number}")
    expect(page.get_by_test_id("not-found")).to_have_text("We could not find that order.")
