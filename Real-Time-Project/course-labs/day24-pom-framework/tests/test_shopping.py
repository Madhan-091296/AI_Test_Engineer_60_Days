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
def test_add_two_products(products):
    products.search("mouse").add_to_cart("Wireless Mouse")
    expect(products.toast).to_have_text("Wireless Mouse added to your cart")
    products.search("clean code").add_to_cart("Clean Code")
    expect(products.header.cart_badge).to_have_text("2")
    cart = products.header.open_cart()
    expect(cart.rows).to_have_count(2)


@pytest.mark.regression
def test_first10_and_express(products):
    cart = products.search("headphones").add_to_cart("Noise Cancelling Headphones").header.open_cart()
    cart.apply_coupon("FIRST10")
    expect(cart.discount).to_have_text("- Rs 200.00")
    cart.express.check()
    expect(cart.total).to_have_text("Rs 7,948.00")


@pytest.mark.smoke
def test_complete_order(products):
    checkout = products.search("mouse").add_to_cart("Wireless Mouse").header.open_cart().checkout()
    order = checkout.fill_address().pay_with_upi().place_order()
    expect(order.confirmation).to_contain_text("is placed")
    expect(order.status).to_have_text("Placed")
    expect(order.total).to_have_text("Rs 799.00")


@pytest.mark.regression
@pytest.mark.parametrize("row", CHECKOUT_ERRORS, ids=[r["case"] for r in CHECKOUT_ERRORS])
def test_checkout_field_errors(products, row):
    checkout = products.search("mouse").add_to_cart("Wireless Mouse").header.open_cart().checkout()
    checkout.fill_address(**{row["field"]: row["value"]}).pay_with_upi()
    checkout.place_order_button.click()
    expect(checkout.error(row["field"])).to_have_text(row["message"])
