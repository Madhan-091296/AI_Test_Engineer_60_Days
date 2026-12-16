# Day 34: API Testing with Playwright

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Yesterday you tested ShopEasy's API by hand in Postman. Today you send the same requests from code with **Playwright's `APIRequestContext`**: the same tool and language as your UI tests, with no browser needed. You write your first API test file: query parameters, JSON bodies, tokens, status codes, error bodies, headers and response time.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | `APIRequestContext`, sending requests, reading responses, tokens, `page.request`, Postman versus code |
| Hands-on lab | 105 min | Twelve API tests on ShopEasy, from a health check to error bodies and security headers |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Create a request context with a base URL, default headers and a timeout.
2. Send GET, POST, PUT, PATCH and DELETE requests with parameters, JSON bodies and headers.
3. Check status codes, headers, JSON bodies and error responses.
4. Use a token in API tests, and explain `page.request`.
5. Decide when to use Postman and when to use code.

**Before you start.** Day 33 done. `pip install pytest-playwright` (already installed). ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A bank's API has 80 endpoints and changes every sprint. Its testers explore each change in Postman, then add the checks that matter to an automated suite that runs on every pull request in two minutes, in the same repository and the same report as the Playwright UI tests. When a developer breaks an error message, the pull request turns red before anyone clicks anything.

## 1. API requests with Playwright

> 💡 **In plain words:** `APIRequestContext` is a browser without a screen: it sends the same requests a page would send and gives you the answers, so you test the kitchen directly instead of ordering through the waiter.

Playwright can send HTTP requests directly. Create a request context with the settings every call shares:

```python
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as p:
    api = p.request.new_context(
        base_url="https://restful-booker.herokuapp.com",
        extra_http_headers={"Accept": "application/json"},   # sent with every request
        timeout=15_000,                                      # never call an API without a timeout
    )

    response = api.get("/booking", params={"firstname": "Asha"})     # GET /booking?firstname=Asha
    print(response.status, response.ok, response.headers["content-type"])
    print(response.json())                                           # the body as Python data

    created = api.post("/booking", data={                            # a dict is sent as JSON
        "firstname": "Asha", "lastname": "Rao", "totalprice": 1500, "depositpaid": True,
        "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-12"},
    })
    expect(created).to_be_ok()                                       # any 2xx; shows the body if not
    booking_id = created.json()["bookingid"]

    api.dispose()                                                    # close connections when done
```

| Need | Code |
| --- | --- |
| Method | `api.get`, `post`, `put`, `patch`, `delete`, `head`, `fetch(url, method=...)` |
| Query parameters | `params={"page": 2}` |
| JSON body | `data={...}` (a dict or list is sent as JSON) |
| Form body | `form={"username": "admin"}` |
| Headers for one call | `headers={"Cookie": f"token={token}"}` |
| Status | `response.status` (number), `response.ok` (True for 2xx) |
| Body | `response.json()`, `response.text()`, `response.body()` (bytes) |
| Headers | `response.headers["content-type"]` (names are lower case) |
| Fail fast | `api.get(url, fail_on_status_code=True)` raises on 4xx and 5xx |

In Pytest, pytest-playwright's `playwright` fixture gives you `playwright.request`, so a fixture can create one context for the whole run (Day 35). In a UI test, `page.request` sends requests that **share the page's cookies**: log in through the UI, then call the API as that user.

Other code-based tools you will meet in job adverts: Python's **Requests** library, and **REST Assured** in Java teams. The ideas you learn today (methods, codes, headers, auth, what to test) are the same in every tool.

## 2. Hands-on lab: your first API test file (105 min)

Write `test_first_api_tests.py` with a module-scoped request context and a fixture that registers a **new customer** and returns their token. Then a test for each:

| # | Test | Checks |
| --- | --- | --- |
| 1 | Health | `expect(response).to_be_ok()`, status "ok" |
| 2 | Books sorted by price | `params=`; content type; every item is a Book; prices sorted |
| 3 | One product, and one that does not exist | 200 with the right name; 404 with the exact error body |
| 4 | Login token, wrong password | Token length; 401 and `invalid_credentials` |
| 5 | The cart needs a token | 401 without, 200 with `Authorization: Bearer ...` |
| 6 | Add two mice and apply FIRST10 | Subtotal 1598; discount 159.8; total 1438.2 |
| 7-10 | Cart errors (parametrised) | Quantity 0 and 11 → 422; out-of-stock product → 409; text product id → 422 |
| 11 | Security headers on a page | `x-content-type-options: nosniff`, `x-frame-options: SAMEORIGIN` |
| 12 | Response time | Under 1 second |

<details><summary>Answer: the complete test file (12 tests)</summary>

```python
"""Day 34: first API tests with Playwright's APIRequestContext, on ShopEasy (http://127.0.0.1:8000).
No browser is started: run with  pytest test_first_api_tests.py"""
import time
import uuid

import pytest
from playwright.sync_api import APIRequestContext, Playwright, expect

BASE = "http://127.0.0.1:8000"


@pytest.fixture(scope="module")
def api(playwright: Playwright) -> APIRequestContext:
    context = playwright.request.new_context(base_url=BASE, extra_http_headers={"Accept": "application/json"},
                                             timeout=15_000)
    yield context
    context.dispose()


@pytest.fixture
def token(api) -> str:
    """A new customer for this test, logged in through the API."""
    email = f"api.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Api Tester", "email": email, "password": "Passw0rd!"}).status == 201
    return api.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health(api):
    response = api.get("/api/health")
    expect(response).to_be_ok()
    assert response.json()["status"] == "ok"


def test_query_parameters(api):
    response = api.get("/api/products", params={"category": "Books", "sort": "price_asc"})   # ?category=Books&sort=price_asc
    assert response.status == 200
    assert response.headers["content-type"].startswith("application/json")
    books = response.json()["items"]
    assert {b["category"] for b in books} == {"Books"}
    prices = [b["price"] for b in books]
    assert prices == sorted(prices)


def test_one_product_and_not_found(api):
    assert api.get("/api/products/1").json()["name"] == "Wireless Mouse"
    missing = api.get("/api/products/999999")
    assert missing.status == 404 and not missing.ok
    assert missing.json() == {"error": {"code": "product_not_found", "message": "Product not found."}}


def test_login_returns_a_token_and_wrong_password_does_not(api, token):
    assert len(token) > 20
    # a wrong password on its OWN new account: on a shared one (Asha), five runs would lock it (Day 30)
    email = f"api.{uuid.uuid4().hex[:8]}@shopeasy.test"
    api.post("/api/auth/register", data={"name": "Api Tester", "email": email, "password": "Passw0rd!"})
    wrong = api.post("/api/auth/login", data={"email": email, "password": "nope"})
    assert wrong.status == 401 and wrong.json()["error"]["code"] == "invalid_credentials"


def test_cart_needs_a_token(api, token):
    assert api.get("/api/cart").status == 401
    assert api.get("/api/cart", headers=auth(token)).status == 200


def test_add_to_cart_and_coupon(api, token):
    cart = api.post("/api/cart/items", data={"product_id": 1, "quantity": 2}, headers=auth(token))
    assert cart.status == 201
    assert cart.json()["subtotal"] == 1598.0                               # 2 x Rs 799
    with_coupon = api.post("/api/cart/coupon", data={"code": "first10"}, headers=auth(token)).json()
    assert with_coupon["discount"] == 159.8 and with_coupon["total"] == 1438.2


@pytest.mark.parametrize("body, status, code", [
    ({"product_id": 1, "quantity": 0}, 422, "invalid_quantity"),
    ({"product_id": 1, "quantity": 11}, 422, "invalid_quantity"),
    ({"product_id": 4, "quantity": 1}, 409, "out_of_stock"),          # the USB-C charger has no stock
    ({"product_id": "one"}, 422, "invalid_product_id"),
], ids=["zero", "eleven", "out_of_stock", "text_id"])
def test_cart_errors(api, token, body, status, code):
    response = api.post("/api/cart/items", data=body, headers=auth(token))
    assert response.status == status
    assert response.json()["error"]["code"] == code


def test_security_headers(api):
    headers = api.get("/products").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "SAMEORIGIN"


def test_response_time(api):
    start = time.perf_counter()
    api.get("/api/products/1")
    assert time.perf_counter() - start < 1.0
```

Expected: 12 passed in a few seconds, with no browser started. The file is in [course-labs/day34-api-with-playwright](../../Real-Time-Project/course-labs/day34-api-with-playwright/).

</details>

Then compare one Postman request from Day 33 with its Playwright test side by side: what is easier in each?

## 3. Assignment (due before Day 35)

1. Add tests for the order flow: place an order with UPI (201, number like SE-10001), get it, cancel it, cancel it again (409).
2. Add a test that a customer cannot read another customer's order (404, not 403: why?).
3. Run the [Phase 5 demo](../../Phase-wise%20Demos/Phase-5-Playwright-API-Visual-A11y/README.md)'s first API tests on JSONPlaceholder (`tests/api/test_first_calls.py`) and compare the two APIs' error styles.

## 4. Quiz

<details><summary>1. Does `APIRequestContext` need a browser?</summary>

No. It sends HTTP requests directly. `page.request` is the exception: it shares a page's cookies.

</details>

<details><summary>2. How do you send `?category=Books&sort=price_asc`?</summary>

`api.get("/api/products", params={"category": "Books", "sort": "price_asc"})`.

</details>

<details><summary>3. What does `response.ok` mean?</summary>

`True` when the status is 2xx, `False` otherwise.

</details>

<details><summary>4. How do you send a JSON body?</summary>

Pass a dictionary as `data=`: Playwright sends it as JSON.

</details>

<details><summary>5. Why does the token fixture register a NEW customer every time?</summary>

So tests never share a cart or orders: they can run in any order and in parallel (Day 30).

</details>

<details><summary>6. How do you measure an API's response time with Playwright?</summary>

`time.perf_counter()` before and after the call; compare the difference with a limit.

</details>

## 5. Interview questions with model answers

<details><summary>1. What do you test in an API?</summary>

Status codes, response body values and types, schema, headers, negative inputs, authentication and authorisation, business rules, response time, and full CRUD flows, including that deleted data is really gone.

</details>

<details><summary>2. How do you handle authentication in API tests?</summary>

Get a token from the auth endpoint once (in a fixture), and send it in the Authorization header or cookie. Also test without a token, with an expired token and with a token for the wrong user.

</details>

<details><summary>3. When do you use Postman and when do you write API tests in code?</summary>

Postman to explore a new endpoint, reproduce a bug and share requests with developers. Code for the regression suite that runs on every change: reviewed like other code, with fixtures that create and clean up data, schema checks, and the same report and CI job as the UI tests.

</details>

## 6. Recap

1. `playwright.request.new_context(base_url=..., extra_http_headers=..., timeout=...)` once, then short calls.
2. `params=` for query strings, `data=` for JSON bodies, `headers=` for one call.
3. Check status, headers, the JSON body, and error bodies exactly.
4. A token per new customer keeps API tests independent.
5. Postman to explore; code to protect every build.
