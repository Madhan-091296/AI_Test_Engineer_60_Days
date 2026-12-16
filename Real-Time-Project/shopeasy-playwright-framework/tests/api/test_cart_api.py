"""REQ-CART: quantities, stock, the FIRST10 coupon and delivery options."""
import pytest

from framework.api.client import ok
from framework.data import builders

pytestmark = pytest.mark.api


def test_adding_the_same_product_twice_adds_up(customer, product_factory):
    product = product_factory(price=300.0)
    customer.api.cart.add(product["id"], 2)
    cart = ok(customer.api.cart.add(product["id"], 3))
    assert cart["items"][0]["quantity"] == 5 and cart["subtotal"] == 1500.0


@pytest.mark.parametrize("quantity", [0, 11, -1, "2"])
def test_quantity_must_be_1_to_10(customer, product_factory, quantity):
    response = customer.api.cart.add(product_factory()["id"], quantity)
    assert response.status == 422 and response.json()["error"]["code"] == "invalid_quantity"


def test_cannot_add_more_than_stock(customer, product_factory):
    product = product_factory(stock=2)
    response = customer.api.cart.add(product["id"], 3)
    assert response.status == 409 and response.json()["error"]["message"] == "Only 2 left in stock."


def test_out_of_stock_product_cannot_be_added(customer, product_factory):
    response = customer.api.cart.add(product_factory(stock=0)["id"], 1)
    assert response.status == 409 and response.json()["error"]["code"] == "out_of_stock"


@pytest.mark.parametrize("price, expected_discount", [(1000.0, 100.0), (1999.0, 199.9), (5000.0, 200.0)],
                         ids=["10_percent", "just_under_cap", "capped_at_200"])
def test_first10_is_10_percent_up_to_200(customer, product_factory, price, expected_discount):
    customer.api.cart.add(product_factory(price=price)["id"], 1)
    cart = ok(customer.api.cart.apply_coupon("first10"))           # codes are not case-sensitive
    assert cart["coupon"] == "FIRST10" and cart["discount"] == expected_discount
    assert cart["total"] == round(price - expected_discount, 2)


def test_first10_only_for_the_first_order(customer, product_factory):
    product = product_factory()
    customer.api.cart.add(product["id"])
    ok(customer.api.orders.place(builders.address() | builders.upi()))
    customer.api.cart.add(product["id"])
    response = customer.api.cart.apply_coupon("FIRST10")
    assert response.status == 422 and response.json()["error"]["code"] == "coupon_not_eligible"


def test_unknown_coupon(customer):
    response = customer.api.cart.apply_coupon("SAVE50")
    assert response.status == 404 and response.json()["error"]["field"] == "coupon"


def test_express_delivery_costs_149(customer, product_factory):
    customer.api.cart.add(product_factory(price=800.0)["id"])
    cart = ok(customer.api.cart.set_delivery("express"))
    assert cart["delivery_fee"] == 149.0 and cart["total"] == 949.0
    assert ok(customer.api.cart.set_delivery("standard"))["total"] == 800.0


def test_remove_item(customer, product_factory):
    product = product_factory()
    customer.api.cart.add(product["id"])
    assert ok(customer.api.cart.remove(product["id"]))["items"] == []
    assert customer.api.cart.remove(product["id"]).status == 404
