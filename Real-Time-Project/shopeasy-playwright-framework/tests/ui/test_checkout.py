"""REQ-CHK in the browser: the order form, field errors, payments, and protection against double orders."""
import re

import pytest
from playwright.sync_api import expect

from framework.api.client import ok
from framework.data import builders
from framework.pages.checkout_page import CheckoutPage

pytestmark = pytest.mark.ui


@pytest.fixture
def checkout(customer, customer_page, product_factory):
    """Something in the cart (via the API), then the checkout page in the browser."""
    def open_with(price=999.0):
        product = product_factory(price=price)
        ok(customer.api.cart.add(product["id"]))
        return CheckoutPage(customer_page).open()
    return open_with


@pytest.mark.smoke
def test_place_order_with_upi(checkout):
    page = checkout().fill_address(builders.address()).choose_payment(builders.upi()).place_order()
    expect(page.confirmation).to_contain_text("is placed")
    expect(page.status).to_have_text("Placed")
    expect(page.number).to_have_text(re.compile(r"^SE-\d{5}$"))
    expect(page.total).to_have_text("Rs 999.00")


@pytest.mark.parametrize("field, value, message", [
    ("full_name", "", "Enter your full name (letters only)."),
    ("phone", "12345", "Enter a 10-digit mobile number starting with 6, 7, 8 or 9."),
    ("pin", "012345", "PIN code must be 6 digits and cannot start with 0."),
    ("state", "", "Choose a state."),
], ids=["name", "phone", "pin", "state"])
def test_field_errors_are_shown_next_to_the_field(checkout, field, value, message):
    form = checkout().fill_address(builders.address(**{field: value})).choose_payment(builders.upi())
    form.place_order_button.click()
    expect(form.error(field)).to_have_text(message)
    expect(form.page).to_have_url(re.compile(r"/checkout$"))       # no order was placed


def test_pay_by_card(checkout):
    page = checkout().fill_address(builders.address()).choose_payment(builders.card()).place_order()
    expect(page.confirmation).to_be_visible()
    expect(page.page.get_by_text("Payment: Card")).to_be_visible()


def test_invalid_card_number(checkout):
    form = checkout().fill_address(builders.address()).choose_payment(builders.card(number=builders.INVALID_CARD))
    form.place_order_button.click()
    expect(form.error("card_number")).to_have_text("Card number is not valid.")


def test_cash_on_delivery_refused_from_5000(checkout):
    form = checkout(price=5200.0).fill_address(builders.address()).choose_payment(builders.cod())
    form.place_order_button.click()
    expect(form.error("payment_method")).to_have_text("Cash on delivery is only for orders under Rs 5,000.")


def test_only_the_chosen_payment_fields_are_shown(checkout):
    form = checkout()
    expect(form.page.get_by_label("UPI ID")).to_be_visible()
    expect(form.page.get_by_label("Card number")).to_be_hidden()
    form.page.get_by_role("radio", name="Credit or debit card").check()
    expect(form.page.get_by_label("Card number")).to_be_visible()
    expect(form.page.get_by_label("UPI ID")).to_be_hidden()


def test_button_is_disabled_while_the_order_is_placed(checkout):
    """A slow server must not let an impatient user place the same order twice."""
    form = checkout().fill_address(builders.address()).choose_payment(builders.upi())

    def slow(route):
        form.page.wait_for_timeout(1500)
        route.continue_()
    form.page.route("**/api/orders", slow)
    form.place_order_button.click()
    # The button's name changes, so look for it by its NEW name: a locator searches again every time it is used.
    busy = form.page.get_by_role("button", name="Placing order...")
    expect(busy).to_be_disabled()
    expect(form.page).to_have_url(re.compile(r"/orders/SE-\d+\?placed=1"))


def test_checkout_with_an_empty_cart_goes_back_to_the_cart(customer_page):
    customer_page.goto("/checkout")
    expect(customer_page).to_have_url(re.compile(r"/cart$"))
