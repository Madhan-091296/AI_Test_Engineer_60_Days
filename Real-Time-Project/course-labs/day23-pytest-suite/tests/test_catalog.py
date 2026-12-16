import pytest
from playwright.sync_api import Page, expect


def price(text: str) -> float:
    return float(text.replace("Rs", "").replace(",", ""))


@pytest.mark.smoke
def test_first_page_has_eight_products(page: Page):
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    expect(page.get_by_test_id("result-count")).to_have_text("12 products")


@pytest.mark.regression
@pytest.mark.parametrize("text, expected", [("mouse", ["Wireless Mouse"]), ("MOUSE", ["Wireless Mouse"]),
                                            ("lamp", ["Desk Lamp"]), ("spaceship", [])])
def test_search(page: Page, text, expected):
    page.goto("/products")
    page.get_by_label("Search products").fill(text)
    page.get_by_role("button", name="Search").click()
    expect(page.get_by_test_id("product-name")).to_have_text(expected)


@pytest.mark.regression
@pytest.mark.parametrize("label, reverse", [("Price (low to high)", False), ("Price (high to low)", True)])
def test_sort_by_price(page: Page, label, reverse):
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    page.get_by_label("Sort by").select_option(label=label)
    expect(page.get_by_label("Sort by")).to_have_value("price_desc" if reverse else "price_asc")
    expect(page.get_by_test_id("loading")).to_be_hidden()
    prices = [price(t) for t in page.get_by_test_id("product-price").all_inner_texts()]
    assert prices == sorted(prices, reverse=reverse), prices
