"""REQ-CHK and REQ-ORD: checkout validation, payments, stock, cancellations, returns and access control."""
import pytest

from framework.api.client import ok
from framework.data import builders

pytestmark = pytest.mark.api


@pytest.fixture
def cart_with(customer, product_factory):
    """cart_with(price=..., stock=...) puts one new product in the customer's cart and returns it."""
    def fill(quantity=1, **product_fields):
        product = product_factory(**product_fields)
        ok(customer.api.cart.add(product["id"], quantity))
        return product
    return fill


@pytest.mark.smoke
def test_place_order_with_upi(customer, cart_with, admin_api):
    product = cart_with(quantity=2, price=450.0, stock=10)
    order = customer.api.orders.place(builders.address() | builders.upi())
    assert order.status == 201
    body = order.json()
    assert body["status"] == "Placed" and body["total"] == 900.0 and body["can_cancel"] is True
    assert ok(admin_api.products.get(product["id"]))["stock"] == 8               # stock went down
    assert ok(customer.api.cart.get())["items"] == []                            # cart emptied


@pytest.mark.parametrize("field, value, code", [
    ("full_name", "A", "invalid_full_name"), ("phone", "5876543210", "invalid_phone"),
    ("phone", "98765", "invalid_phone"), ("address", "123", "invalid_address"), ("city", "B4ngalore", "invalid_city"),
    ("state", "Goa", "invalid_state"), ("pin", "060001", "invalid_pin"), ("pin", "56001", "invalid_pin"),
])
def test_address_validation(customer, cart_with, field, value, code):
    cart_with()
    response = customer.api.orders.place(builders.address(**{field: value}) | builders.upi())
    assert response.status == 422
    assert response.json()["error"] == response.json()["error"] | {"code": code, "field": field}


@pytest.mark.parametrize("payment, code", [
    (builders.card(number=builders.INVALID_CARD), "invalid_card_number"),
    (builders.card(expiry="01/20"), "card_expired"),
    (builders.card(cvv="12"), "invalid_card_cvv"),
    (builders.upi("not-an-upi-id"), "invalid_upi_id"),
    (builders.netbanking(bank="Unknown Bank"), "invalid_bank"),
    ({"payment_method": "crypto"}, "invalid_payment_method"),
], ids=["luhn", "expired", "cvv", "upi", "bank", "method"])
def test_payment_validation(customer, cart_with, payment, code):
    cart_with()
    response = customer.api.orders.place(builders.address() | payment)
    assert response.status == 422 and response.json()["error"]["code"] == code


@pytest.mark.parametrize("payment", [builders.card(), builders.netbanking(), builders.cod()], ids=["card", "netbanking", "cod"])
def test_other_payment_methods(customer, cart_with, payment):
    cart_with(price=999.0)
    assert customer.api.orders.place(builders.address() | payment).status == 201


@pytest.mark.parametrize("price, allowed", [(4999.0, True), (5000.0, False)], ids=["4999_ok", "5000_refused"])
def test_cash_on_delivery_only_under_5000(customer, cart_with, price, allowed):
    cart_with(price=price)
    response = customer.api.orders.place(builders.address() | builders.cod())
    assert (response.status == 201) is allowed


def test_empty_cart_cannot_be_ordered(customer):
    response = customer.api.orders.place(builders.address() | builders.upi())
    assert response.status == 422 and response.json()["error"]["code"] == "cart_empty"


def test_cancel_gives_the_stock_back(customer, cart_with, admin_api):
    product = cart_with(quantity=3, stock=10)
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    assert ok(customer.api.orders.cancel(number))["status"] == "Cancelled"
    assert ok(admin_api.products.get(product["id"]))["stock"] == 10


def test_shipped_order_cannot_be_cancelled(customer, cart_with, admin_api):
    cart_with()
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    ok(admin_api.orders.set_status(number, "Shipped"))
    response = customer.api.orders.cancel(number)
    assert response.status == 409 and response.json()["error"]["code"] == "cannot_cancel"


@pytest.mark.parametrize("days_ago, allowed", [(0, True), (14, True), (15, False)])
def test_return_window_is_14_days(customer, cart_with, api, days_ago, allowed):
    cart_with()
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    ok(api.test_support.mark_delivered(number, days_ago))
    response = customer.api.orders.request_return(number)
    assert (response.status == 200) is allowed


def test_final_sale_items_cannot_be_returned(customer, cart_with, api):
    cart_with(final_sale=True)
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    ok(api.test_support.mark_delivered(number, 1))
    response = customer.api.orders.request_return(number)
    assert response.status == 409 and response.json()["error"]["code"] == "final_sale"


@pytest.mark.security
def test_customers_cannot_see_each_others_orders(customer, cart_with, api, admin_api):
    cart_with()
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    other = builders.new_user()
    ok(api.auth.register(**other))
    intruder = api.with_token(ok(api.auth.login(other["email"], other["password"]))["token"])
    assert intruder.orders.get(number).status == 404          # 404, not 403: do not even confirm it exists
    assert intruder.orders.cancel(number).status == 404
    assert admin_api.orders.get(number).status == 200


def test_admin_status_flow(customer, cart_with, admin_api):
    cart_with()
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    assert admin_api.orders.set_status(number, "Delivered").status == 409     # cannot skip Shipped
    assert ok(admin_api.orders.set_status(number, "Shipped"))["status"] == "Shipped"
    delivered = ok(admin_api.orders.set_status(number, "Delivered"))
    assert delivered["status"] == "Delivered" and delivered["can_return"] is True
