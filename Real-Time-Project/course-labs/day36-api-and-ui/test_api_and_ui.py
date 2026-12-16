"""Day 36: API and UI in the same test, on ShopEasy (http://127.0.0.1:8000)."""
from jsonschema import validate
from playwright.sync_api import Page, expect

PRODUCT_PAGE_SCHEMA = {
    "type": "object", "required": ["items", "total", "page", "pages"],
    "properties": {"items": {"type": "array", "items": {
        "type": "object", "required": ["id", "name", "price", "stock", "in_stock"],
        "properties": {"price": {"type": "number", "exclusiveMinimum": 0}, "in_stock": {"type": "boolean"}}}}},
}


def test_page_shows_exactly_what_the_api_returns(page: Page):
    """1. The UI shows what the API returns: same names, same order, same prices."""
    api_items = page.request.get("/api/products", params={"sort": "price_desc"}).json()["items"]
    page.goto("/products?sort=price_desc")
    expect(page.get_by_test_id("product-name")).to_have_text([p["name"] for p in api_items])
    expect(page.get_by_test_id("product-price")).to_have_text([f"Rs {p['price']:,.2f}" for p in api_items])


def test_call_made_by_the_page_matches_the_contract(page: Page):
    """2. Check the API call the page itself makes."""
    with page.expect_response(lambda r: "/api/products" in r.url) as response_info:
        page.goto("/products")
    response = response_info.value
    assert response.status == 200 and response.request.method == "GET"
    validate(response.json(), PRODUCT_PAGE_SCHEMA)


def test_set_up_through_the_api_check_in_the_ui(logged_in_page: Page):
    """3. Fill the cart through the API in milliseconds; check the cart PAGE.
    page.request shares the browser's cookies, so the API calls are made as the logged-in customer."""
    page = logged_in_page
    assert page.request.post("/api/cart/items", data={"product_id": 1, "quantity": 2}).status == 201
    assert page.request.put("/api/cart/delivery", data={"delivery": "express"}).ok
    page.goto("/cart")
    expect(page.get_by_test_id("cart-row")).to_have_count(1)
    expect(page.get_by_test_id("summary-total")).to_have_text("Rs 1,747.00")      # 2 x 799 + 149


def test_act_in_the_ui_check_in_the_api(logged_in_page: Page):
    """4. Do it in the UI; prove the server stored it (not just the screen)."""
    page = logged_in_page
    page.goto("/products/5")
    page.get_by_label("Quantity").fill("3")
    page.get_by_role("button", name="Add to cart").click()
    expect(page.get_by_test_id("cart-badge")).to_have_text("3")
    cart = page.request.get("/api/cart").json()
    assert [(i["name"], i["quantity"]) for i in cart["items"]] == [("Clean Code", 3)]


def test_what_the_user_sees_when_the_api_fails(logged_in_page: Page):
    """5. Make one API call fail and check the UI handles it."""
    page = logged_in_page
    page.route("**/api/cart/items", lambda route: route.fulfill(
        status=409, json={"error": {"code": "out_of_stock", "message": "This product is out of stock."}}))
    page.goto("/products/1")
    page.get_by_role("button", name="Add to cart").click()
    expect(page.get_by_test_id("toast")).to_have_text("This product is out of stock.")
    expect(page.get_by_test_id("cart-badge")).to_be_hidden()
