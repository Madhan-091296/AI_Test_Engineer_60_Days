import allure
import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

CHECKOUT_ERRORS = read_data("checkout_errors.json")


@pytest.mark.regression
@pytest.mark.parametrize("label, reverse", [("Price (low to high)", False), ("Price (high to low)", True)])
def test_sort_by_price(products, label, reverse):
    prices = products.sort_by(label).price_values()
    assert prices == sorted(prices, reverse=reverse), prices


@pytest.mark.smoke
def test_add_two_products(products, product_factory):
    lamp, mug = product_factory(), product_factory()                 # products only this test knows
    products.search(lamp["name"]).add_to_cart(lamp["name"])
    products.search(mug["name"]).add_to_cart(mug["name"])
    expect(products.header.cart_badge).to_have_text("2")
    expect(products.header.open_cart().rows).to_have_count(2)


@pytest.mark.regression
def test_first10_and_express(products, product_factory):
    big = product_factory(price=7999.0)
    cart = products.search(big["name"]).add_to_cart(big["name"]).header.open_cart()
    cart.apply_coupon("FIRST10")
    expect(cart.discount).to_have_text("- Rs 200.00")
    cart.express.check()
    expect(cart.total).to_have_text("Rs 7,948.00")


@allure.feature("Checkout")
@allure.story("Pay with UPI")
@pytest.mark.smoke
def test_complete_order(products, product_factory):
    item = product_factory(price=799.0, stock=1)                     # stock 1: nobody else can buy it first
    with allure.step("Put the product in the cart"):
        cart = products.search(item["name"]).add_to_cart(item["name"]).header.open_cart()
    with allure.step("Fill the address and pay with UPI"):
        order = cart.checkout().fill_address().pay_with_upi().place_order()
    with allure.step("The order is confirmed with the right total"):
        expect(order.confirmation).to_contain_text("is placed")
        expect(order.total).to_have_text("Rs 799.00")


@pytest.mark.regression
@pytest.mark.parametrize("row", CHECKOUT_ERRORS, ids=[r["case"] for r in CHECKOUT_ERRORS])
def test_checkout_field_errors(products, product_factory, row):
    item = product_factory()
    checkout = products.search(item["name"]).add_to_cart(item["name"]).header.open_cart().checkout()
    checkout.fill_address(**{row["field"]: row["value"]}).pay_with_upi()
    checkout.place_order_button.click()
    expect(checkout.error(row["field"])).to_have_text(row["message"])
