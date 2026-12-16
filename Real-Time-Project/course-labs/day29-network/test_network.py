"""Day 29: control ShopEasy's product API from the test. ShopEasy must run on http://127.0.0.1:8000."""
import base64
import json
import re

from playwright.sync_api import Browser, Page, expect

PRODUCTS_API = "**/api/products?*"


def one_product(**overrides) -> dict:
    product = {"id": 99, "name": "Mocked Kettle", "category": "Home", "price": 1234.5, "stock": 2, "in_stock": True,
               "description": "", "final_sale": False} | overrides
    return {"items": [product], "total": 1, "page": 1, "pages": 1, "page_size": 8}


def test_listen_to_the_api_calls(page: Page):
    calls = []
    page.on("request", lambda request: calls.append(f"{request.method} {request.url}") if "/api/" in request.url else None)
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    assert any(re.search(r"GET .*/api/products\?q=&category=&sort=name_asc&page=1", c) for c in calls), calls


def test_mocked_list_is_shown_exactly(page: Page):
    page.route(PRODUCTS_API, lambda route: route.fulfill(json=one_product(final_sale=True)))
    page.goto("/products")
    card = page.get_by_test_id("product-card")
    expect(card).to_have_count(1)
    expect(card.get_by_test_id("product-price")).to_have_text("Rs 1,234.50")
    expect(card.get_by_test_id("product-stock")).to_have_text("Only 2 left")
    expect(card).to_contain_text("Final Sale")


def test_empty_list(page: Page):
    page.route(PRODUCTS_API, lambda route: route.fulfill(json={"items": [], "total": 0, "page": 1, "pages": 1, "page_size": 8}))
    page.goto("/products")
    expect(page.get_by_test_id("empty-state")).to_have_text("No products match your search.")


def test_server_error_then_retry(page: Page):
    page.route(PRODUCTS_API, lambda route: route.fulfill(status=500, body="Internal Server Error"))
    page.goto("/products")
    expect(page.get_by_test_id("load-error")).to_be_visible()
    page.unroute(PRODUCTS_API)
    page.get_by_role("button", name="Try again").click()
    expect(page.get_by_test_id("product-card")).to_have_count(8)


def test_network_down(page: Page):
    page.route(PRODUCTS_API, lambda route: route.abort())
    page.goto("/products")
    expect(page.get_by_test_id("load-error")).to_be_visible()


def test_very_long_name_does_not_break_the_card(page: Page):
    long_name = "Extra Large Ergonomic " * 12
    page.route(PRODUCTS_API, lambda route: route.fulfill(json=one_product(name=long_name.strip())))
    page.goto("/products")
    card = page.get_by_test_id("product-card")
    expect(card.get_by_role("button", name="Add to cart")).to_be_visible()     # still usable
    assert card.bounding_box()["width"] <= page.viewport_size["width"]


def test_modify_the_real_response(page: Page):
    """Let the real call happen, then change one product: here, mark the first one out of stock."""
    def first_out_of_stock(route):
        response = route.fetch()
        data = response.json()
        data["items"][0] |= {"stock": 0, "in_stock": False}
        route.fulfill(response=response, json=data)
    page.route(PRODUCTS_API, first_out_of_stock)
    page.goto("/products")
    first = page.get_by_test_id("product-card").first
    expect(first.get_by_test_id("product-stock")).to_have_text("Out of stock")
    expect(first.get_by_role("button", name="Add to cart")).to_be_disabled()


def test_wait_for_and_check_the_request(page: Page):
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    with page.expect_request(lambda r: "/api/products" in r.url and "q=lamp" in r.url) as request_info:
        page.get_by_label("Search products").fill("lamp")
        page.get_by_role("button", name="Search").click()
    assert request_info.value.method == "GET"
    response = request_info.value.response()
    assert response.status == 200 and response.json()["total"] == 1


def test_record_and_replay_with_har(browser: Browser, base_url, tmp_path):
    har = tmp_path / "products.har"
    context = browser.new_context(base_url=base_url)            # 1. record the real answers
    page = context.new_page()
    page.route_from_har(har, url=PRODUCTS_API, update=True, update_content="embed")
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    context.close()                                              # the HAR file is written now

    data = json.loads(har.read_text(encoding="utf-8"))            # 2. edit the recording
    content = data["log"]["entries"][0]["response"]["content"]
    text = base64.b64decode(content["text"]) if content.get("encoding") == "base64" else content["text"].encode()
    body = json.loads(text)
    body["items"][0]["name"] = "Recorded Mug"
    content.pop("encoding", None)
    content["text"] = json.dumps(body)
    content.pop("size", None)
    har.write_text(json.dumps(data), encoding="utf-8")

    context = browser.new_context(base_url=base_url)            # 3. replay: the server is never asked
    page = context.new_page()
    page.route_from_har(har, url=PRODUCTS_API, not_found="abort")
    page.goto("/products")
    expect(page.get_by_test_id("product-name").first).to_have_text("Recorded Mug")
    context.close()
