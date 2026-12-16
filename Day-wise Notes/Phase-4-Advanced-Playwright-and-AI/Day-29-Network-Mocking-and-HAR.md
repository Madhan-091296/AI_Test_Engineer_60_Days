# Day 29: Network Mocking and HAR Replay

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Every web page talks to servers. Today you take control of that conversation: listen to it, block parts of it, replace answers with your own (mocking), change real answers, wait for and inspect specific calls, and record a whole conversation to replay it later (HAR). With this, you can test error pages, empty states and strange data that a real server rarely gives you, in milliseconds.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Requests and responses, listening, `route` (abort, fulfill, continue, fetch and modify), what to mock, waiting for calls, HAR record and replay |
| Hands-on lab | 90 min | Nine network tests on ShopEasy's product API, from listening to HAR replay |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Listen to a page's requests and responses, and wait for a specific one.
2. Block, mock and modify network responses with `page.route`.
3. Test error, empty and unusual-data cases that are hard to create on a real server.
4. Record network traffic to a HAR file, edit it and replay it.
5. Explain what mocking does not prove.

**Before you start.** Day 28 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A payments start-up must show the right message when the card network is down, when a payment takes 30 seconds, and when the bank returns an unusual error code. None of these can be created on demand on the real bank's servers. With network mocking, the tester makes the "bank" answer exactly what each test needs, in milliseconds.

## 1. The page's conversation with servers

> 💡 **In plain words:** a web page is a customer in a restaurant: every picture, price list and "add to cart" is an order (a **request**) to the kitchen, and every plate that comes back is a **response**. Today you stand at the kitchen door.

Open http://127.0.0.1:8000/products with DevTools > **Network**: the page loads its HTML, script and styles, then asks `/api/products?q=&category=&sort=name_asc&page=1` for the products as JSON. That JSON is what the page shows as cards. Every search, filter and page change is another call.

Listen from a test:

```python
page.on("request", lambda request: print(">>", request.method, request.url))
page.on("response", lambda response: print("<<", response.status, response.url))
page.on("requestfailed", lambda request: print("FAILED", request.url, request.failure))
```

Useful for finding which calls a feature makes, and for checks such as "no request returned 500 during checkout". The lab's first test lists ShopEasy's API calls this way.

## 2. Intercepting requests with `route`

![Network routing](../images/d27-network-route.svg)

> 💡 **In plain words:** mocking the network is like a film studio's fake phone call: you script exactly what the "other side" says ("payment failed"), so you can test situations that are hard to create for real.

`page.route(pattern, handler)` catches every matching request before it leaves the browser. The handler decides what happens:

| Handler call | Effect |
| --- | --- |
| `route.abort()` | The request fails, as if the network were down |
| `route.fulfill(...)` | Answer with your own response; the server is never called |
| `route.continue_(...)` | Send the request on, optionally with changed headers, method or body |
| `route.fetch()` then `route.fulfill(response=..., ...)` | Get the real response, change it, then answer with it |
| `route.fallback()` | Let the next matching route (or the network) handle it |

Patterns: a glob such as `"**/api/v1/fruits"` or `"**/*.{png,jpg}"`, a regular expression (`re.compile(r"/api/orders/\d+")`), or a function that receives the URL. `context.route(...)` does the same for every page in the context; `page.unroute(pattern)` removes a route.

### Block

```python
page.route("**/*.{png,jpg,jpeg,svg}", lambda route: route.abort())          # faster tests
page.route(re.compile(r"google-analytics|hotjar"), lambda route: route.abort())  # no third-party noise
```

### Mock

```python
def test_mocked_fruit_list(page: Page):
    page.route("*/**/api/v1/fruits", lambda route: route.fulfill(json=[{"name": "Strawberry", "id": 21}]))
    page.goto("https://demo.playwright.dev/api-mocking")
    expect(page.get_by_text("Strawberry")).to_be_visible()
```

`fulfill` options: `status=`, `json=` (sets the JSON body and content type), `body=`, `headers=`, `content_type=`, or `path=` to answer with a file.

### Modify a real response

```python
def test_modify_real_response(page: Page):
    def add_fruit(route):
        response = route.fetch()                     # the real response from the server
        fruits = response.json()
        fruits.append({"name": "Loquat", "id": 100})
        route.fulfill(response=response, json=fruits)

    page.route("*/**/api/v1/fruits", add_fruit)
    page.goto("https://demo.playwright.dev/api-mocking")
    expect(page.get_by_text("Loquat", exact=True)).to_be_visible()
    expect(page.get_by_text("Strawberry")).to_be_visible()     # the real data is still there
```

Useful when the real data is almost right: add one very long product name, set one price to zero, mark one item out of stock.

### Change the request

```python
page.route("**/api/**", lambda route: route.continue_(headers={**route.request.headers, "X-Feature": "new-checkout"}))
```

## 3. What to mock: the cases real servers rarely give you

| Case | Mock | What to check |
| --- | --- | --- |
| Server error | `route.fulfill(status=500, body="Internal Server Error")` | A friendly error message, a retry button, no crash |
| Empty data | `route.fulfill(json=[])` | An empty state ("No results"), not a blank page |
| Not logged in | `route.fulfill(status=401)` | Redirect to login, data not shown |
| Network down | `route.abort()` | Offline message; the form keeps what was typed |
| Unusual data | `fulfill(json=[{"name": "A" * 300}])` | Layout does not break; text is wrapped or cut |
| Slow server | Network throttling (Day 40) or a slow test endpoint | Spinner shown, no double submit |

Mocks test the **front end's** behaviour. They do not prove the real server works, so keep some end-to-end tests unmocked, and keep mocks in step with the real API (Day 35 checks the real API's contract).

## 4. Waiting for and checking calls

```python
with page.expect_response("**/api/v1/fruits") as response_info:
    page.goto("https://demo.playwright.dev/api-mocking")
response = response_info.value
assert response.status == 200
assert response.json()[0]["name"]

# check what the page SENT: did the form post the right data?
with page.expect_request(lambda r: "/api/orders" in r.url and r.method == "POST") as request_info:
    page.get_by_role("button", name="Place order").click()
sent = request_info.value.post_data_json                  # the JSON body the checkout form sent
assert sent["payment_method"] == "upi" and sent["pin"] == "560001"
```

Start waiting **before** the action that triggers the call (the `with` block), or the call may finish before you start listening.

## 5. Record and replay: HAR files

> 💡 **In plain words:** a HAR file is a recording of a phone conversation. Record the real server's answers once, then play the recording back in tests: same answers every time, even when the server is down or its data changes.

A **HAR** (HTTP Archive) file stores requests and responses as JSON. Record:

```python
page.route_from_har("hars/fruits.har", url="*/**/api/v1/fruits", update=True, update_content="embed")
page.goto("https://demo.playwright.dev/api-mocking")
# the file is written when the context closes
```

Replay:

```python
page.route_from_har("hars/fruits.har", url="*/**/api/v1/fruits", not_found="abort")
page.goto("https://demo.playwright.dev/api-mocking")    # the list comes from the file
```

- `url=` limits recording and replay to the calls you care about.
- `not_found="abort"` fails calls that are not in the file; `"fallback"` sends them to the network.
- Response bodies may be stored base64-encoded. The demo's `test_record_and_replay_with_har` decodes one, adds "Recorded Mango", saves it, and replays: the page shows the mango, which proves the server was never asked.
- Re-record when the API changes, and review HAR files before committing them: they can contain tokens and personal data.

The command line can record too: `playwright open --save-har=fruits.har --save-har-glob="**/api/**" https://demo.playwright.dev/api-mocking`.

## 6. Hands-on lab: control ShopEasy's product API (90 min)

ShopEasy's products page gets its list from `GET /api/products?...`. Write a test for each, in [course-labs/day29-network](../../Real-Time-Project/course-labs/day29-network/):

| # | Test | What it shows |
| --- | --- | --- |
| 1 | Listen to requests while the page loads; find the products call and its query | Listening |
| 2 | Mock one product (price 1234.5, stock 2, Final Sale): the card shows exactly that | `fulfill(json=...)` |
| 3 | Mock an empty list | The empty state |
| 4 | Mock a 500 error, then remove the route and click Try again | Error state and recovery (`unroute`) |
| 5 | Abort the request | Network down |
| 6 | Mock a 260-character product name | Layout with unusual data |
| 7 | Let the real call happen, then mark the first product out of stock | `fetch()` + `fulfill(response=...)` |
| 8 | Search for "lamp" and check the request the page sent, and its response | `expect_request` |
| 9 | Record the product call to a HAR, rename the first product in the file, replay it | HAR |

<details><summary>Answer: the nine tests</summary>

```python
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
```

With `conftest.py` giving `base_url = "http://127.0.0.1:8000"`. Expected: 9 passed. The real-time framework has more of these in `tests/ui/test_catalog.py`, including a slow server and a product name that tries to run a script (XSS).

</details>

The [Phase 4 demo](../../Phase-wise%20Demos/Phase-4-Playwright-Framework/README.md) does the same on a public practice page (https://demo.playwright.dev/api-mocking) if you want more practice.

## 7. Assignment (due before Day 30)

1. Mock ShopEasy's `POST /api/cart/items` to return 409 with `{"error": {"code": "out_of_stock", "message": "This product is out of stock."}}` and check what the user sees.
2. Add a `no_failed_requests` check: collect responses with status 500 or more during a full shopping journey and assert there are none.
3. Write down three things in ShopEasy you would test with mocks and three you would never mock, and why.

## 8. Quiz

<details><summary>1. What is the difference between `route.abort()`, `route.fulfill()` and `route.continue_()`?</summary>

`abort` fails the request; `fulfill` answers it with your own response without calling the server; `continue_` sends it on to the server, optionally changed.

</details>

<details><summary>2. How do you change one field in a real API response?</summary>

In the route handler: `response = route.fetch()`, change `response.json()`, then `route.fulfill(response=response, json=changed)`.

</details>

<details><summary>3. Why must you start `expect_response` before the click?</summary>

The response can arrive during the click; a listener started afterwards may miss it.

</details>

<details><summary>4. What does a HAR file contain, and why review it before committing?</summary>

Recorded requests and responses. They can include tokens, cookies and personal data.

</details>

<details><summary>5. What does mocking not prove?</summary>

That the real server works or that the real API still matches the mock. Keep some unmocked end-to-end tests and contract checks.

</details>

## 9. Interview questions with model answers

<details><summary>1. When would you mock network calls in UI tests?</summary>

To test how the UI handles errors, empty data, slow responses or unusual values that are hard to create on a real backend, and to isolate UI tests from unstable third parties. I keep some end-to-end tests unmocked and check the real API's contract separately, so mocks cannot drift from reality.

</details>

<details><summary>2. How do you test a page when the backend is not ready yet?</summary>

Mock the agreed API contract with `page.route` and `fulfill`, or replay a HAR recorded from a prototype. When the backend is ready, run the same tests unmocked and compare.

</details>

## 10. Recap

1. Listen to requests and responses; wait for the call you need, starting before the action.
2. `route` blocks, mocks, modifies or forwards any request.
3. Mock the cases real servers rarely give you: errors, empty, unusual, offline.
4. HAR files record real traffic once and replay it reliably; review them before committing.
5. Mocks test the front end; keep unmocked tests and contract checks for the real API.
