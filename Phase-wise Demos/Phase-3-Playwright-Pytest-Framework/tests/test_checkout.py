"""Checkout: end-to-end purchase, totals arithmetic, required-field errors from JSON."""
import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

CHECKOUT_ERRORS = read_data("checkout_errors.json")


@pytest.mark.smoke
def test_complete_purchase(inventory):
    checkout = inventory.add_to_cart("Sauce Labs Backpack").open_cart().checkout()
    checkout.fill_details("Asha", "Rao", "560001")
    expect(checkout.total).to_have_text("Total: $32.39")
    expect(checkout.finish().complete_header).to_have_text("Thank you for your order!")


@pytest.mark.regression
def test_totals_add_up(inventory):
    checkout = (inventory.add_to_cart("Sauce Labs Backpack")
                .add_to_cart("Sauce Labs Bike Light")
                .open_cart().checkout().fill_details("Asha", "Rao", "560001"))
    expect(checkout.total).to_be_visible()                       # wait for the overview page first
    t = checkout.totals()
    assert t["item_total"] == 39.98                              # 29.99 + 9.99
    assert t["tax"] == round(t["item_total"] * 0.08, 2)          # 8% tax
    assert round(t["item_total"] + t["tax"], 2) == t["total"]    # never compare floats unrounded


@pytest.mark.regression
@pytest.mark.parametrize("row", CHECKOUT_ERRORS, ids=[r["case"] for r in CHECKOUT_ERRORS])
def test_required_fields(inventory, row):
    checkout = inventory.add_to_cart("Sauce Labs Backpack").open_cart().checkout()
    checkout.fill_details(row["first"], row["last"], row["postal"])
    expect(checkout.error).to_have_text(row["error"])
