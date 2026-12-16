# Day 36: API and UI Together

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

The best tests use the API and the UI together: the API to set up data in milliseconds and to check what was really stored, the browser to check what the user sees. Today you learn five patterns that mix the two, and why each catches bugs that neither level finds alone. Playwright makes this one tool and one test.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 40 min | Five hybrid patterns, `page.request` and shared cookies, checking the page's own API calls, end-to-end journeys |
| Hands-on lab | 110 min | Five hybrid tests on ShopEasy; study the real-time framework's end-to-end journeys |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Set up test data through the API and test only the behaviour in the UI.
2. Check that the page shows exactly what the API returns.
3. Check the API calls the page makes against a contract.
4. Prove that what the UI did was stored on the server.
5. Design an end-to-end journey that mixes UI steps and API checks.

**Before you start.** Day 35 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** An online travel agency's UI tests took 40 minutes because each one booked a trip through six screens before testing the seventh. After switching to "create the booking through the API, test the screen", the suite ran in 9 minutes. The same team found a bug no other test had: the confirmation page showed the right price while the API had stored a different one. Only a test that checked both saw it.

## 1. API and UI together

![API and UI together](../images/d29-api-ui-hybrid.svg)

> 💡 **In plain words:** a page is a shop window and the API is the stockroom. API + UI tests check that the window shows exactly what is in the stockroom, and they use the stockroom's back door to set up the window quickly.

Three basic ideas, all with one tool (section 2 turns them into five patterns):

| Pattern | How | Why |
| --- | --- | --- |
| Set up through the API, check in the UI | `page.request.post(...)` creates data, then the UI shows it | Faster and more stable than clicking through setup screens |
| The UI shows what the API returns | Read the API, then compare with the page | Catches display bugs: missing items, wrong order, wrong format |
| Check the calls the UI makes | `page.expect_response` / `expect_request` | Catches wrong payloads and broken contracts behind a working-looking page |

`page.request` shares the page's cookies: after a UI login, it calls the API as the same user.

## 2. Five patterns on ShopEasy

| # | Pattern | Catches |
| --- | --- | --- |
| 1 | The page shows exactly what the API returns | Display bugs: missing items, wrong order, wrong price format |
| 2 | The page's own API call matches the contract | A page that works only because the API returned something odd |
| 3 | Set up through the API, check in the UI | Slow, flaky set-up through screens; lets the UI test focus |
| 4 | Act in the UI, check in the API | A screen that shows success while the server stored something else |
| 5 | Make one API call fail, check the UI | Missing error messages; blank pages |

```python
# course-labs/day36-api-and-ui/test_api_and_ui.py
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
```

`page.request` sends API requests **as the browser's user**: after logging in through the UI, `page.request.get("/api/cart")` returns that customer's cart. In `conftest.py` the new customer is registered with `page.request` and then logs in through the form:

```python
import uuid

import pytest


@pytest.fixture(scope="session")
def base_url():
    return "http://127.0.0.1:8000"


@pytest.fixture
def logged_in_page(page, base_url):
    """A new customer, registered through page.request (which shares the page's cookies), then logged in through the UI."""
    email = f"hybrid.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert page.request.post("/api/auth/register", data={"name": "Hybrid Tester", "email": email, "password": "Passw0rd!"}).ok
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    page.get_by_test_id("user-name").wait_for()
    return page
```

## 3. End-to-end journeys

A few tests follow a customer from start to finish, mixing UI steps with API checks of what was stored. From the real-time framework (`tests/e2e/test_purchase_journeys.py`):

```python
"""End-to-end journeys: what a real customer does, start to finish, checked in the UI and in the API."""
import re

import pytest
from playwright.sync_api import expect

from framework.api.client import ok
from framework.data import builders
from framework.pages.checkout_page import CheckoutPage
from framework.pages.login_page import LoginPage
from framework.pages.order_page import OrderPage
from framework.pages.orders_page import OrdersPage

pytestmark = pytest.mark.e2e


@pytest.mark.smoke
def test_first_purchase_with_coupon_and_express_delivery(page, customer, admin_api):
    """The most important journey, entirely through the UI, like a real first-time customer."""
    products = LoginPage(page).open().login(customer.email, customer.password).wait_for_results()
    products.search("headphones").add_to_cart("Noise Cancelling Headphones")
    expect(products.header.cart_badge).to_have_text("1")

    cart = products.header.open_cart()
    cart.apply_coupon("FIRST10").choose_express()
    expect(cart.total).to_have_text("Rs 7,948.00")                # 7,999 - 200 (capped) + 149

    order = cart.checkout().fill_address(builders.address()).choose_payment(builders.card()).place_order()
    expect(order.confirmation).to_be_visible()
    number = order.number.inner_text()

    saved = ok(customer.api.orders.get(number))                    # the database agrees with the screen
    assert (saved["subtotal"], saved["discount"], saved["delivery_fee"], saved["total"]) == (7999, 200, 149, 7948)
    assert saved["payment_method"] == "card" and saved["coupon"] == "FIRST10"

    ok(admin_api.orders.set_status(number, "Shipped"))             # the warehouse ships it
    orders = OrdersPage(page).open()
    expect(orders.row(number).get_by_test_id("order-status")).to_have_text("Shipped")


def test_api_setup_then_ui_checkout(customer, customer_page, product_factory):
    """Hybrid: build the cart through the API in milliseconds, test only the checkout in the browser."""
    kettle = product_factory(name=builders.unique("Kettle"), price=1800.0, stock=4)
    ok(customer.api.cart.add(kettle["id"], 2))
    order = CheckoutPage(customer_page).open().fill_address(builders.address(city="Pune", state="Maharashtra",
                                                                            pin="411001")) \
        .choose_payment(builders.netbanking("ICICI Bank")).place_order()
    expect(order.total).to_have_text("Rs 3,600.00")
    expect(order.page.get_by_text("Pune, Maharashtra 411001")).to_be_visible()
    assert ok(customer.api.products.get(kettle["id"]))["stock"] == 2


def test_cancel_and_stock_comes_back(customer, customer_page, product_factory):
    lamp = product_factory(stock=5)
    ok(customer.api.cart.add(lamp["id"], 5))
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    assert ok(customer.api.products.get(lamp["id"]))["in_stock"] is False
    OrderPage(customer_page).open_number(number).cancel()
    expect(OrderPage(customer_page).status).to_have_text("Cancelled")
    assert ok(customer.api.products.get(lamp["id"]))["stock"] == 5


@pytest.mark.security
def test_another_customers_order_page_is_not_found(customer, product_factory, page, api):
    ok(customer.api.cart.add(product_factory()["id"]))
    number = ok(customer.api.orders.place(builders.address() | builders.upi()))["number"]
    other = builders.new_user()
    ok(api.auth.register(**other))
    LoginPage(page).open().login(other["email"], other["password"])
    expect(page).to_have_url(re.compile(r"/products"))
    page.goto(f"/orders/{number}")
    expect(page.get_by_test_id("not-found")).to_have_text("We could not find that order.")
```

Keep end-to-end journeys **few** (the most important paths), and test each rule at the lowest level that can prove it (Day 2's test pyramid).

## 4. Hands-on lab (110 min)

### Part A: Five patterns (60 min)

Write one test per pattern in section 2 on ShopEasy, then compare with [course-labs/day36-api-and-ui](../../Real-Time-Project/course-labs/day36-api-and-ui/) (expected: 5 passed).

### Part B: Study the journeys (25 min)

Run `pytest tests/e2e -v --headed --slowmo 300` in the real-time framework. For each journey, write which steps are UI and which are API, and why.

### Part C: Your journey (25 min)

Write an end-to-end test for returns: place an order through the API, mark it delivered 3 days ago with the test-support API (`api.test_support.mark_delivered(number, 3)`), request the return **in the UI**, then check the status **through the API**.

## 5. Assignment (due before Day 37)

1. Add a pattern-4 test for reviews: write a review in the UI, then check through the API that the product's rating changed.
2. Add a pattern-5 test for checkout: make `POST /api/orders` return 500 and decide what the user should see. What does ShopEasy show?
3. Draw the test pyramid for ShopEasy's checkout: which checks belong in unit, API, UI and end-to-end tests?

## 6. Quiz

<details><summary>1. What is special about `page.request`?</summary>

It shares the page's cookies, so API calls are made as the user logged in on that page.

</details>

<details><summary>2. Why set up data through the API in a UI test?</summary>

It is much faster and more stable than clicking through set-up screens, and it lets the UI test check only the behaviour it is about.

</details>

<details><summary>3. Which bug does "act in the UI, check in the API" find that a UI-only test misses?</summary>

A screen that shows success while the server stored something different (or nothing).

</details>

<details><summary>4. How do you check the API call the page makes?</summary>

`with page.expect_response(...) as info:` around the action, then check `info.value`'s status, method and JSON (for example against a schema).

</details>

<details><summary>5. Why keep end-to-end journeys few?</summary>

They are slower and break for more reasons; test each rule at the lowest level that can prove it, and keep end-to-end tests for the most important paths.

</details>

## 7. Interview questions with model answers

<details><summary>1. How do you combine API and UI testing?</summary>

UI tests create their data through the API instead of clicking through setup screens; some tests compare what the page shows with what the API returns; and UI tests check the calls the page makes with `expect_request` and `expect_response`. With Playwright it is one tool and one test.

</details>

<details><summary>2. Give an example of a bug only a hybrid test finds.</summary>

The order confirmation page shows the right total while the API stored a different one (for example the discount applied twice on the server). A UI-only test sees the right number; an API-only test may not check what the page shows; a test that checks both catches it.

</details>

## 8. Recap

1. The API sets up and verifies; the browser shows what the user sees.
2. Five patterns: page = API, contract of the page's calls, API set-up, UI action + API check, failing API + UI.
3. `page.request` acts as the logged-in user.
4. End-to-end journeys mix UI steps and API checks; keep them few.
5. Test each rule at the lowest level that proves it.

> 🧭 **Industry skills module for this point in the course:** [Module 1: SQL and Database Testing](../Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md): after API + UI, the third layer, the database underneath.
