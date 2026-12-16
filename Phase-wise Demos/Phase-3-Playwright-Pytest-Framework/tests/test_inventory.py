"""Product list and sorting (Python list skills from Day 15 used in the assertions)."""
import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_six_products_are_listed(inventory):
    expect(inventory.items).to_have_count(6)


@pytest.mark.regression
@pytest.mark.parametrize("option, value, key, reverse", [
    ("Name (A to Z)", "az", "name", False),
    ("Name (Z to A)", "za", "name", True),
    ("Price (low to high)", "lohi", "price", False),
    ("Price (high to low)", "hilo", "price", True),
])
def test_sorting(inventory, option, value, key, reverse):
    inventory.sort_by(option)
    expect(inventory.sort).to_have_value(value)          # the dropdown shows the chosen option
    values = inventory.product_names() if key == "name" else inventory.product_prices()
    assert values == sorted(values, reverse=reverse), f"{option}: got {values}"
