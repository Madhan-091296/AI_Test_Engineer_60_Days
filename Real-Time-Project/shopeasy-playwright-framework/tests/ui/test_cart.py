"""REQ-CART in the browser: badge, quantities, remove (with a confirm dialog), coupon, delivery, totals."""
import pytest
from playwright.sync_api import expect

from framework.api.client import ok
from framework.data import builders
from framework.pages.cart_page import CartPage
from framework.pages.products_page import ProductsPage

pytestmark = pytest.mark.ui


@pytest.fixture
def cart(customer, customer_page, product_factory):
    """Two products put in the cart through the API (fast), then the cart page opened in the browser."""
    mug = product_factory(name=builders.unique("Mug"), price=300.0, stock=20)
    lamp = product_factory(name=builders.unique("Lamp"), price=1500.0, stock=20)
    ok(customer.api.cart.add(mug["id"], 2))
    ok(customer.api.cart.add(lamp["id"], 1))
    cart_page = CartPage(customer_page).open()
    cart_page.mug, cart_page.lamp = mug["name"], lamp["name"]
    return cart_page


@pytest.mark.smoke
def test_add_from_the_list_updates_the_badge(customer_page):
    products = ProductsPage(customer_page).open().add_to_cart("Ceramic Coffee Mug")
    expect(products.toast).to_have_text("Ceramic Coffee Mug added to your cart")
    expect(products.header.cart_badge).to_have_text("1")


def test_cart_shows_lines_and_totals(cart):
    expect(cart.rows).to_have_count(2)
    expect(cart.row(cart.mug).get_by_test_id("line-total")).to_have_text("Rs 600.00")
    expect(cart.subtotal).to_have_text("Rs 2,100.00")
    expect(cart.delivery).to_have_text("Free")
    expect(cart.total).to_have_text("Rs 2,100.00")


def test_change_quantity(cart):
    cart.set_quantity(cart.mug, 5)
    expect(cart.row(cart.mug).get_by_test_id("line-total")).to_have_text("Rs 1,500.00")
    expect(cart.total).to_have_text("Rs 3,000.00")
    expect(cart.header.cart_badge).to_have_text("6")


def test_remove_after_confirming(cart):
    cart.remove(cart.mug)
    expect(cart.rows).to_have_count(1)
    expect(cart.total).to_have_text("Rs 1,500.00")
    expect(cart.header.cart_badge).to_have_text("1")


def test_cancel_in_the_dialog_keeps_the_item(cart):
    cart.remove(cart.mug, confirm=False)
    expect(cart.rows).to_have_count(2)


def test_removing_everything_shows_the_empty_cart(cart):
    cart.remove(cart.mug)
    cart.remove(cart.lamp)
    expect(cart.empty).to_be_visible()
    expect(cart.header.cart_badge).to_be_hidden()


def test_first10_coupon(cart):
    cart.apply_coupon("FIRST10")
    expect(cart.coupon_applied).to_contain_text("FIRST10")
    expect(cart.discount).to_have_text("- Rs 200.00")           # 10% of 2,100 is 210, capped at 200
    expect(cart.total).to_have_text("Rs 1,900.00")
    cart.remove_coupon_button.click()
    expect(cart.total).to_have_text("Rs 2,100.00")


def test_unknown_coupon_message(cart):
    cart.apply_coupon("SAVE50")
    expect(cart.coupon_message).to_have_text("This coupon code does not exist.")
    expect(cart.coupon_applied).to_be_hidden()


def test_express_delivery(cart):
    cart.choose_express()
    expect(cart.delivery).to_have_text("Rs 149.00")
    expect(cart.total).to_have_text("Rs 2,249.00")
    cart.page.reload()                                           # the choice is saved on the server
    expect(cart.express).to_be_checked()


def test_totals_add_up(cart):
    cart.apply_coupon("FIRST10")
    cart.choose_express()
    expect(cart.delivery).to_have_text("Rs 149.00")
    t = cart.totals()
    assert round(t["subtotal"] - t["discount"] + t["delivery"], 2) == t["total"], t
