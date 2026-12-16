"""Sorting, cart and checkout using the saved login state (Days 23-25)."""
import pytest
from playwright.sync_api import expect


@pytest.mark.regression
@pytest.mark.parametrize("label, reverse", [("Price (low to high)", False), ("Price (high to low)", True)])
def test_price_sorting(inventory, label, reverse):
    prices = inventory.sort_by(label).price_values()
    assert prices == sorted(prices, reverse=reverse)


@pytest.mark.regression
def test_name_sorting_z_to_a(inventory):
    inventory.sort_by("Name (Z to A)")
    names = inventory.names.all_inner_texts()
    assert names == sorted(names, reverse=True)


@pytest.mark.smoke
def test_add_two_items_and_open_cart(inventory):
    inventory.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bike Light")
    expect(inventory.cart_badge).to_have_text("2")
    cart = inventory.open_cart()
    expect(cart.item_names).to_have_text(["Sauce Labs Backpack", "Sauce Labs Bike Light"])


@pytest.mark.regression
def test_remove_item_hides_badge(inventory):
    inventory.add_to_cart("Sauce Labs Backpack").remove("Sauce Labs Backpack")
    expect(inventory.cart_badge).to_be_hidden()


@pytest.mark.smoke
def test_complete_checkout_with_correct_total(inventory):
    checkout = inventory.add_to_cart("Sauce Labs Backpack").open_cart().checkout()
    checkout.fill_details("Asha", "Rao", "560001")
    expect(checkout.item_total).to_have_text("Item total: $29.99")
    expect(checkout.tax).to_have_text("Tax: $2.40")
    expect(checkout.total).to_have_text("Total: $32.39")
    expect(checkout.finish().complete_header).to_have_text("Thank you for your order!")


@pytest.mark.regression
@pytest.mark.parametrize("first, last, postal, error", [
    ("", "Rao", "560001", "Error: First Name is required"),
    ("Asha", "", "560001", "Error: Last Name is required"),
    ("Asha", "Rao", "", "Error: Postal Code is required"),
], ids=["first_name", "last_name", "postal_code"])
def test_checkout_required_fields(inventory, first, last, postal, error):
    checkout = inventory.add_to_cart("Sauce Labs Backpack").open_cart().checkout()
    checkout.fill_details(first, last, postal)
    expect(checkout.error).to_have_text(error)
