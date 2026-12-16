"""Cart tests: badge count, cart contents in order, remove."""
import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_add_one_item_updates_badge(inventory):
    inventory.add_to_cart("Sauce Labs Backpack")
    expect(inventory.header.cart_badge).to_have_text("1")


@pytest.mark.regression
def test_cart_lists_added_items_in_order(inventory):
    cart = inventory.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bike Light").open_cart()
    expect(cart.item_names).to_have_text(["Sauce Labs Backpack", "Sauce Labs Bike Light"])


@pytest.mark.regression
def test_remove_item_hides_badge(inventory):
    inventory.add_to_cart("Sauce Labs Backpack").remove_from_cart("Sauce Labs Backpack")
    expect(inventory.header.cart_badge).to_be_hidden()      # the badge disappears when the cart is empty
    assert inventory.header.cart_count() == 0
