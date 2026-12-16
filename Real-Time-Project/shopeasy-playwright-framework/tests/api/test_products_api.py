"""REQ-CAT and REQ-ADMIN: catalogue search, filters, sorting, paging, product admin and reviews."""
import pytest

from framework.api.client import ok
from framework.data import builders

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_first_page_has_eight_products(api):
    page = ok(api.products.list())
    assert page["page_size"] == 8 and len(page["items"]) == 8 and page["pages"] >= 2


def test_search_ignores_upper_and_lower_case(api):
    names = [p["name"] for p in ok(api.products.list(q="MOUSE"))["items"]]
    assert "Wireless Mouse" in names


def test_category_filter(api):
    items = ok(api.products.list(category="Books"))["items"]
    assert items and {p["category"] for p in items} == {"Books"}


@pytest.mark.parametrize("sort, reverse", [("price_asc", False), ("price_desc", True)])
def test_sort_by_price(api, sort, reverse):
    prices = [p["price"] for p in ok(api.products.list(sort=sort))["items"]]
    assert prices == sorted(prices, reverse=reverse)


def test_pages_do_not_overlap(api):
    first = {p["id"] for p in ok(api.products.list(page=1))["items"]}
    second = {p["id"] for p in ok(api.products.list(page=2))["items"]}
    assert second and not first & second


@pytest.mark.parametrize("params, code", [({"sort": "cheapest"}, "invalid_sort"), ({"page": 0}, "invalid_page"),
                                          ({"category": "Toys"}, "invalid_category")])
def test_invalid_list_parameters(api, params, code):
    response = api.products.list(**params)
    assert response.status == 422 and response.json()["error"]["code"] == code


def test_unknown_product_returns_404(api):
    assert api.products.get(999999).status == 404


@pytest.mark.smoke
def test_admin_can_create_a_product(admin_api, product_factory):
    product = product_factory(name=builders.unique("Phone Stand"), price=349.0, stock=5)
    assert product["in_stock"] is True and product["price"] == 349.0
    assert ok(admin_api.products.get(product["id"]))["name"] == product["name"]


@pytest.mark.security
def test_customers_cannot_change_products(customer, api):
    assert customer.api.products.create(builders.product()).status == 403
    assert api.products.create(builders.product()).status == 401          # not logged in at all


@pytest.mark.parametrize("field, value", [("price", -1), ("price", 0), ("price", "100"), ("stock", -5),
                                          ("stock", 2.5), ("name", "X"), ("category", "Toys")])
def test_product_validation(admin_api, field, value):
    response = admin_api.products.create(builders.product(**{field: value}))
    assert response.status == 422 and response.json()["error"]["field"] == field


def test_patch_changes_only_the_given_field(admin_api, product_factory):
    product = product_factory(price=500.0, stock=7)
    changed = ok(admin_api.products.patch(product["id"], {"price": 450.0}))
    assert changed["price"] == 450.0 and changed["stock"] == 7 and changed["name"] == product["name"]


def test_deleted_product_is_gone(admin_api):
    product = ok(admin_api.products.create(builders.product()))
    assert admin_api.products.delete(product["id"]).status == 204
    assert admin_api.products.get(product["id"]).status == 404


def test_customer_can_review_once(customer, product_factory):
    product = product_factory()
    reviewed = customer.api.products.review(product["id"], 4, "Good value for money.")
    assert reviewed.status == 201 and reviewed.json()["rating"] == 4.0
    again = customer.api.products.review(product["id"], 5, "Changed my mind.")
    assert again.status == 409


@pytest.mark.parametrize("rating, comment, field", [(6, "Too good", "rating"), (0, "Too bad", "rating"),
                                                    (4, "ok", "comment")])
def test_review_validation(customer, rating, comment, field):
    response = customer.api.products.review(1, rating, comment)
    assert response.status == 422 and response.json()["error"]["field"] == field
