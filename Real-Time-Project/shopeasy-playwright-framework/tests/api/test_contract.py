"""Contract tests: the shape of every response the UI and other clients rely on."""
import pytest
from jsonschema import validate

from framework.api.client import ok
from framework.data import builders
from framework.schemas.contracts import CART, ERROR, ORDER, PRODUCT, PRODUCT_PAGE

pytestmark = [pytest.mark.api, pytest.mark.contract]


def test_product_list_contract(api):
    validate(ok(api.products.list()), PRODUCT_PAGE)


def test_product_contract(api):
    validate(ok(api.products.get(1)), PRODUCT)


def test_cart_contract(customer):
    customer.api.cart.add(1)
    validate(ok(customer.api.cart.get()), CART)


def test_order_contract(customer, product_factory):
    customer.api.cart.add(product_factory()["id"])
    validate(ok(customer.api.orders.place(builders.address() | builders.upi())), ORDER)


@pytest.mark.parametrize("call", [lambda api: api.products.get(999999), lambda api: api.cart.get(),
                                  lambda api: api.auth.login("nobody@shopeasy.test", "x")],
                         ids=["404", "401", "invalid_login"])
def test_every_error_has_the_same_shape(api, call):
    validate(call(api).json(), ERROR)


def test_openapi_documents_the_main_endpoints(api_context):
    spec = ok(api_context.get("/openapi.json"))
    for path in ["/api/auth/login", "/api/products", "/api/cart/items", "/api/orders", "/api/orders/{number}/cancel"]:
        assert path in spec["paths"], f"{path} is missing from the OpenAPI document"
