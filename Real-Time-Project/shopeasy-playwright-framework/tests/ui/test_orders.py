"""REQ-ORD in the browser: order history, cancelling (dialog), returns, CSV export."""
import csv
import io

import pytest
from playwright.sync_api import expect

from framework.api.client import ok
from framework.data import builders
from framework.pages.order_page import OrderPage
from framework.pages.orders_page import OrdersPage

pytestmark = pytest.mark.ui


@pytest.fixture
def placed_order(customer, product_factory):
    """An order placed through the API: fast setup, so the test can focus on the order pages."""
    ok(customer.api.cart.add(product_factory(price=750.0)["id"], 2))
    return ok(customer.api.orders.place(builders.address() | builders.upi()))


def test_order_appears_in_my_orders(customer_page, placed_order):
    orders = OrdersPage(customer_page).open()
    row = orders.row(placed_order["number"])
    expect(row.get_by_test_id("order-status")).to_have_text("Placed")
    expect(row).to_contain_text("Rs 1,500.00")


def test_new_customer_has_no_orders(customer_page):
    expect(OrdersPage(customer_page).open().no_orders).to_be_visible()


def test_cancel_an_order(customer_page, placed_order):
    order = OrderPage(customer_page).open_number(placed_order["number"]).cancel()
    expect(order.status).to_have_text("Cancelled")
    expect(order.cancel_button).to_be_hidden()


def test_return_a_delivered_order(customer_page, placed_order, api):
    ok(api.test_support.mark_delivered(placed_order["number"], days_ago=3))
    order = OrderPage(customer_page).open_number(placed_order["number"]).request_return()
    expect(order.status).to_have_text("Return requested")


def test_no_return_button_after_14_days(customer_page, placed_order, api):
    ok(api.test_support.mark_delivered(placed_order["number"], days_ago=20))
    order = OrderPage(customer_page).open_number(placed_order["number"])
    expect(order.status).to_have_text("Delivered")
    expect(order.return_button).to_be_hidden()


def test_download_orders_as_csv(customer_page, placed_order, tmp_path):
    orders = OrdersPage(customer_page).open()
    with customer_page.expect_download() as download_info:
        orders.export_link.click()
    download = download_info.value
    assert download.suggested_filename == "shopeasy-orders.csv"
    path = tmp_path / download.suggested_filename
    download.save_as(path)
    rows = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))
    assert rows == [{"order_number": placed_order["number"], "date": placed_order["created_at"][:10],
                     "status": "Placed", "items": "2", "total": "1500.00"}]
