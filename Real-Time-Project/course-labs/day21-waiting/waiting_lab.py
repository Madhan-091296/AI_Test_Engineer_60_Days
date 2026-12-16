"""Day 21 lab answer: six experiments that show how Playwright waits (ShopEasy on http://127.0.0.1:8000)."""
import re

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8000"


def log_in(page, email="asha@shopeasy.test"):
    page.goto(f"{BASE}/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_be_visible()      # wait for something the user sees


with sync_playwright() as p:
    p.request.new_context().post(f"{BASE}/api/test/reset")
    browser = p.chromium.launch()
    page = browser.new_page()

    # 1. Reading once versus waiting: the product list is drawn after an API call
    page.goto(f"{BASE}/products")
    print("1. count() right after goto:", page.get_by_test_id("product-card").count())   # often 0
    expect(page.get_by_test_id("product-card")).to_have_count(8)                          # waits
    print("   after expect:", page.get_by_test_id("product-card").count())

    # 2. A slow server: make the product API take 2 seconds, then 7 seconds
    def slow(seconds):
        def handler(route):
            page.wait_for_timeout(seconds * 1000)   # NOT time.sleep(): that would freeze Playwright itself
            route.continue_()
        return handler

    page.route("**/api/products?*", slow(2))
    page.goto(f"{BASE}/products")
    expect(page.get_by_test_id("loading")).to_be_visible()        # the spinner shows while waiting
    expect(page.get_by_test_id("product-card")).to_have_count(8)  # 2 s < 5 s default: passes
    expect(page.get_by_test_id("loading")).to_be_hidden()
    print("2. 2-second API: passed with the default 5-second timeout")
    page.unroute("**/api/products?*")
    page.route("**/api/products?*", slow(7))
    page.goto(f"{BASE}/products")
    try:
        expect(page.get_by_test_id("product-card")).to_have_count(8)
    except AssertionError:
        print("   7-second API: failed after the default 5 seconds")
    page.goto(f"{BASE}/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8, timeout=10_000)   # only this step waits longer
    print("   7-second API: passed with timeout=10_000 on that one assertion")
    page.unroute("**/api/products?*")

    # 3. Actionability: Playwright waits for the button to be enabled before clicking
    log_in(page)
    page.goto(f"{BASE}/products?q=charger")
    button = page.get_by_test_id("product-card").first.get_by_role("button", name="Add to cart")
    expect(button).to_be_disabled()
    try:
        button.click(timeout=2000)
    except PlaywrightTimeout as error:
        print("3. click on a disabled button:", str(error).splitlines()[0])

    # 4. Things that appear and disappear: the toast lives for 3 seconds
    page.goto(f"{BASE}/products?q=mouse")
    page.get_by_role("button", name="Add to cart").click()
    toast = page.get_by_test_id("toast")
    expect(toast).to_have_text("Wireless Mouse added to your cart")
    expect(toast).to_be_hidden(timeout=5000)
    expect(page.get_by_test_id("cart-badge")).to_have_text("1")
    print("4. toast appeared, then disappeared; badge = 1")

    # 5. Waiting for a network response, and checking it
    with page.expect_response("**/api/cart/items") as response_info:
        page.get_by_role("button", name="Add to cart").click()
    response = response_info.value
    print("5. POST /api/cart/items ->", response.status, "quantity now", response.json()["items"][0]["quantity"])

    # 6. Waiting for navigation: the order page after checkout
    page.goto(f"{BASE}/checkout")
    page.get_by_label("Full name").fill("Asha Rao")
    page.get_by_label("Mobile number").fill("9876543210")
    page.get_by_label("Address").fill("12 MG Road")
    page.get_by_label("City").fill("Bengaluru")
    page.get_by_label("PIN code").fill("560001")
    page.get_by_label("State").select_option("Karnataka")
    page.get_by_label("UPI ID").fill("asha@okbank")
    page.get_by_role("button", name="Place order").click()
    page.wait_for_url(re.compile(r"/orders/SE-\d+\?placed=1"))
    expect(page.get_by_test_id("order-confirmation")).to_contain_text("is placed")
    print("6. order placed:", page.get_by_test_id("order-number").inner_text())
    browser.close()
