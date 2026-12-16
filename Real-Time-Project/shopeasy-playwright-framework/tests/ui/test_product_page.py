"""REQ-CAT-DETAIL and REQ-REV: product details, adding a quantity, reviews."""
import pytest
from playwright.sync_api import expect

from framework.pages.product_page import ProductPage

pytestmark = pytest.mark.ui


def test_product_details(page, product_factory):
    product = product_factory(name="Bamboo Cutting Board", price=1299.0, stock=12, final_sale=True)
    details = ProductPage(page).open_id(product["id"])
    expect(details.name).to_have_text("Bamboo Cutting Board")
    expect(details.price).to_have_text("Rs 1,299.00")
    expect(details.stock).to_have_text("In stock")
    expect(details.final_sale).to_be_visible()


@pytest.mark.smoke
def test_add_two_to_the_cart(customer_page, product_factory, customer):
    product = product_factory()
    details = ProductPage(customer_page).open_id(product["id"]).add_to_cart(quantity=2)
    expect(details.toast).to_have_text(f"{product['name']} added to your cart")
    expect(details.header.cart_badge).to_have_text("2")
    assert customer.api.cart.get().json()["items"][0]["quantity"] == 2      # the server agrees


def test_cannot_add_more_than_stock(customer_page, product_factory):
    product = product_factory(stock=2)
    details = ProductPage(customer_page).open_id(product["id"]).add_to_cart(quantity=3)
    expect(details.toast).to_have_text("Only 2 left in stock.")
    expect(details.header.cart_badge).to_be_hidden()


def test_write_a_review(customer_page, product_factory):
    product = product_factory()
    details = ProductPage(customer_page).open_id(product["id"])
    expect(details.rating).to_have_text("No reviews yet")
    details.write_review(5, "Exactly as described.")
    expect(details.reviews).to_have_count(1)
    expect(details.reviews.first).to_contain_text("Exactly as described.")
    expect(details.rating).to_have_text("5.0 out of 5 (1 reviews)")


def test_review_needs_a_rating(customer_page, product_factory):
    details = ProductPage(customer_page).open_id(product_factory()["id"]).write_review(None, "No stars given")
    expect(details.review_message).to_have_text("Rating must be a whole number from 1 to 5.")


def test_visitors_must_log_in_to_review(page):
    ProductPage(page).open_id(1)
    expect(page.get_by_role("link", name="Log in").last).to_have_attribute("href", "/login?next=/products/1")
