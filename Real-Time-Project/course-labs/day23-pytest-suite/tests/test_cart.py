import pytest
from playwright.sync_api import Page, expect


def add(page: Page, product: str):
    page.goto(f"/products?q={product}")
    card = page.get_by_test_id("product-card").filter(has_text=product)
    card.get_by_role("button", name="Add to cart").click()
    expect(page.get_by_test_id("toast")).to_have_text(f"{product} added to your cart")


@pytest.mark.smoke
def test_add_to_cart_updates_badge(logged_in: Page):
    add(logged_in, "Wireless Mouse")
    expect(logged_in.get_by_test_id("cart-badge")).to_have_text("1")


@pytest.mark.regression
def test_express_delivery_total(logged_in: Page):
    add(logged_in, "Wireless Mouse")
    logged_in.goto("/cart")
    logged_in.get_by_label("Express").check()
    expect(logged_in.get_by_test_id("summary-total")).to_have_text("Rs 948.00")


@pytest.mark.regression
def test_first10_is_capped_at_200(logged_in: Page):
    add(logged_in, "Noise Cancelling Headphones")
    logged_in.goto("/cart")
    logged_in.get_by_label("Coupon code").fill("FIRST10")
    logged_in.get_by_role("button", name="Apply").click()
    expect(logged_in.get_by_test_id("summary-discount")).to_have_text("- Rs 200.00")
    expect(logged_in.get_by_test_id("summary-total")).to_have_text("Rs 7,799.00")
