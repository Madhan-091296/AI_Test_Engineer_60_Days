"""Day 26: five tests that fail ON PURPOSE. Run: pytest broken_examples
Before reading the code, read each failure and decide: product bug, test bug, timing, order dependence?
They live outside tests/ so the normal suite stays green."""
from playwright.sync_api import expect

from framework.api.client import ok
from framework.pages.cart_page import CartPage
from framework.pages.checkout_page import CheckoutPage
from framework.pages.products_page import ProductsPage


def test_1_log_in(page, customer):
    page.goto("/login")
    page.get_by_label("E-mail").fill(customer.email, timeout=3000)
    page.get_by_label("Password").fill(customer.password)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Test")


def test_2_first_page_shows_eight_products(page):
    page.goto("/products")
    assert page.get_by_test_id("product-card").count() == 8


def test_3_first10_discount_on_headphones(customer, customer_page):
    ok(customer.api.cart.add(3))                       # Noise Cancelling Headphones, Rs 7,999
    cart = CartPage(customer_page).open().apply_coupon("FIRST10")
    expect(cart.discount).to_have_text("- Rs 799.90", timeout=3000)


CART_FROM_TEST_4A = {}          # shared state between tests: a warning sign


def test_4a_add_a_mouse(customer, customer_page):
    products = ProductsPage(customer_page).open().search("mouse").add_to_cart("Wireless Mouse")
    expect(products.header.cart_badge).to_have_text("1")
    CART_FROM_TEST_4A["email"] = customer.email


def test_4b_the_mouse_is_still_in_the_cart(customer_page):
    cart = CartPage(customer_page).open()
    expect(cart.rows).to_have_count(1, timeout=3000)


def test_5_pay_with_upi(customer, customer_page):
    ok(customer.api.cart.add(1))
    checkout = CheckoutPage(customer_page).open()
    checkout.page.get_by_label("UPI").check(timeout=3000)
