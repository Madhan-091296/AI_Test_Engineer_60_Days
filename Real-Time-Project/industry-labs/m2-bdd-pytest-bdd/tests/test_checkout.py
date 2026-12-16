"""Step definitions for features/checkout.feature."""
import re

from playwright.sync_api import expect
from pytest_bdd import parsers, scenarios, then, when

from framework.pages.checkout_page import CheckoutPage

scenarios("checkout.feature")

USUAL_ADDRESS = {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road, Indiranagar",
                 "city": "Bengaluru", "state": "Karnataka", "pin": "560001"}


@when("I check out with this address:", target_fixture="checkout")
def checkout_with_table(page, datatable):
    """A Gherkin data table arrives as a list of rows: [["full_name", "Asha Rao"], ["phone", ...], ...]."""
    address = {field: value for field, value in datatable}
    return CheckoutPage(page).open().fill_address(address)


@when("I check out with my usual address", target_fixture="checkout")
def checkout_usual(page):
    return CheckoutPage(page).open().fill_address(USUAL_ADDRESS)


@when(parsers.parse('I check out with my usual address but {field} "{value}"'), target_fixture="checkout")
def checkout_with_one_change(page, field, value):
    return CheckoutPage(page).open().fill_address(USUAL_ADDRESS | {field: value})


@when(parsers.parse('I pay by UPI with "{upi_id}"'))
def pay_by_upi(checkout, upi_id):
    checkout.choose_payment({"payment_method": "upi", "upi_id": upi_id}).place_order_button.click()


@when("I pay by cash on delivery")
def pay_cash(checkout):
    checkout.choose_payment({"payment_method": "cod"}).place_order_button.click()


@then("I see my order confirmation")
def order_confirmation(page):
    expect(page.get_by_test_id("order-confirmation")).to_be_visible()
    expect(page.get_by_test_id("order-number")).to_have_text(re.compile(r"SE-\d{5}"))


@then(parsers.parse('the order total is "{amount}"'))
def order_total(page, amount):
    expect(page.get_by_test_id("order-total")).to_have_text(amount)


@then(parsers.parse('I see the error "{message}" for "{field}"'))
def field_error(checkout, message, field):
    expect(checkout.error(field)).to_have_text(message)
