"""Step definitions for features/coupon.feature."""
from playwright.sync_api import expect
from pytest_bdd import parsers, scenarios, then, when

from framework.pages.cart_page import CartPage

scenarios("coupon.feature")        # every scenario in the file becomes a pytest test


@when(parsers.parse('I apply the coupon "{code}"'), target_fixture="cart")
def apply_coupon(page, code):
    cart = CartPage(page).open()
    return cart.apply_coupon(code)


@then(parsers.parse('the discount is "{amount}"'))
def discount_is(cart, amount):
    expect(cart.discount).to_have_text(amount)


@then(parsers.parse('the total is "{amount}"'))
def total_is(cart, amount):
    expect(cart.total).to_have_text(amount)


@then(parsers.parse('I see the coupon message "{message}"'))
def coupon_message(cart, message):
    expect(cart.coupon_message).to_have_text(message)
