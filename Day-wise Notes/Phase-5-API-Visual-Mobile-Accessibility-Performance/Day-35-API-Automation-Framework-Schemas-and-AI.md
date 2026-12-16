# Day 35: API Automation Framework, Schemas and AI

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Yesterday's test file works, but as a suite it would repeat URLs and tokens everywhere and leave data behind. Today you study and build the API layer of a professional framework: a client with one method per endpoint, fixtures for connections, users and data with clean-up, JSON Schema contracts, and tests organised by business rule. You use the [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md) as the reference, and generate tests from ShopEasy's OpenAPI document with AI.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | From script to suite, the API client, fixtures, contracts with JSON Schema, error contracts, OpenAPI, AI test generation |
| Hands-on lab | 100 min | Build an API layer for ShopEasy's cart and orders; compare with the real-time framework; AI-generated tests from the OpenAPI file |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Build an API client on Playwright's `APIRequestContext`, with one method per endpoint.
2. Write fixtures for the connection, an admin, a new customer per test, and data that cleans up after itself.
3. Validate responses and error responses with JSON Schema.
4. Organise API tests by business rule, including findings and boundaries.
5. Generate API tests from an OpenAPI document with AI, and review them.

**Before you start.** Day 34 done. `pip install jsonschema`. The real-time framework installed (`pip install -r requirements.txt` in `Real-Time-Project/shopeasy-playwright-framework`).

## At work: where today's skill is used

> 🏢 **At work.** A hospital appointment system ships an API with 60 endpoints and a Swagger document. The tester has a week. With an API client, fixtures and AI-generated first drafts from the Swagger file, the tester automates 120 checks in three days, and every one cleans up after itself so the suite can run on every pull request, in parallel.

## 1. From script to suite

| Problem in a script | Fix in a framework | Where in the real-time framework |
| --- | --- | --- |
| URLs and headers in every test | One request context with the base URL and headers | `api_context` fixture |
| Paths typed everywhere | A client: one method per endpoint | `framework/api/client.py` |
| A token passed by hand | The client carries it: `api.with_token(token)` | `ShopEasyApi.with_token` |
| Tests share an account | A new customer per test | `customer` fixture |
| Data left behind | Factories that delete what they create | `product_factory` fixture |
| "Is the body right?" checked field by field | A schema: the contract | `framework/schemas/contracts.py` |

## 2. The API client

![API test with fixtures](../images/d29-api-test-fixture.svg)

> 💡 **In plain words:** an API client is a TV remote for the API: one button per endpoint, so tests press `customer.api.cart.add(...)` instead of building URLs, headers and tokens every time.

```python
# framework/api/client.py
"""ShopEasy API client built on Playwright's APIRequestContext.

    api = ShopEasyApi(request_context)              # anonymous
    customer = api.with_token(token)                # the same API as a logged-in user
    customer.cart.add(product_id=1, quantity=2)

Methods return Playwright APIResponse objects, so tests can check status codes and bodies themselves.
Use `ok(response)` in fixtures and setup steps: it fails loudly, with the body, when a call does not succeed.
"""
from playwright.sync_api import APIRequestContext, APIResponse


def ok(response: APIResponse):
    """Return the JSON body of a successful response, or fail with everything needed to debug it."""
    if not response.ok:
        raise AssertionError(f"{response.url} returned {response.status}: {response.text()}")
    return response.json() if response.text() else None


class _Resource:
    def __init__(self, api: "ShopEasyApi"):
        self.api = api

    def _call(self, method: str, path: str, **kwargs) -> APIResponse:
        return self.api.call(method, path, **kwargs)


class AuthApi(_Resource):
    def register(self, name: str, email: str, password: str) -> APIResponse:
        return self._call("post", "/api/auth/register", data={"name": name, "email": email, "password": password})

    def login(self, email: str, password: str) -> APIResponse:
        return self._call("post", "/api/auth/login", data={"email": email, "password": password})

    def logout(self) -> APIResponse:
        return self._call("post", "/api/auth/logout")

    def me(self) -> APIResponse:
        return self._call("get", "/api/me")


class ProductsApi(_Resource):
    def list(self, **params) -> APIResponse:
        return self._call("get", "/api/products", params=params)

    def get(self, product_id: int) -> APIResponse:
        return self._call("get", f"/api/products/{product_id}")

    def create(self, product: dict) -> APIResponse:
        return self._call("post", "/api/products", data=product)

    def replace(self, product_id: int, product: dict) -> APIResponse:
        return self._call("put", f"/api/products/{product_id}", data=product)

    def patch(self, product_id: int, fields: dict) -> APIResponse:
        return self._call("patch", f"/api/products/{product_id}", data=fields)

    def delete(self, product_id: int) -> APIResponse:
        return self._call("delete", f"/api/products/{product_id}")

    def review(self, product_id: int, rating, comment: str) -> APIResponse:
        return self._call("post", f"/api/products/{product_id}/reviews", data={"rating": rating, "comment": comment})


class CartApi(_Resource):
    def get(self) -> APIResponse:
        return self._call("get", "/api/cart")

    def add(self, product_id, quantity=1) -> APIResponse:
        return self._call("post", "/api/cart/items", data={"product_id": product_id, "quantity": quantity})

    def set_quantity(self, product_id: int, quantity) -> APIResponse:
        return self._call("patch", f"/api/cart/items/{product_id}", data={"quantity": quantity})

    def remove(self, product_id: int) -> APIResponse:
        return self._call("delete", f"/api/cart/items/{product_id}")

    def apply_coupon(self, code: str) -> APIResponse:
        return self._call("post", "/api/cart/coupon", data={"code": code})

    def remove_coupon(self) -> APIResponse:
        return self._call("delete", "/api/cart/coupon")

    def set_delivery(self, delivery: str) -> APIResponse:
        return self._call("put", "/api/cart/delivery", data={"delivery": delivery})


class OrdersApi(_Resource):
    def place(self, details: dict) -> APIResponse:
        return self._call("post", "/api/orders", data=details)

    def list(self) -> APIResponse:
        return self._call("get", "/api/orders")

    def get(self, number: str) -> APIResponse:
        return self._call("get", f"/api/orders/{number}")

    def cancel(self, number: str) -> APIResponse:
        return self._call("post", f"/api/orders/{number}/cancel")

    def request_return(self, number: str) -> APIResponse:
        return self._call("post", f"/api/orders/{number}/return")

    def set_status(self, number: str, status: str) -> APIResponse:
        return self._call("patch", f"/api/orders/{number}/status", data={"status": status})


class TestSupportApi(_Resource):
    __test__ = False                     # not a Pytest test class, despite the name

    def reset(self) -> APIResponse:
        return self._call("post", "/api/test/reset")

    def mark_delivered(self, number: str, days_ago: int = 0) -> APIResponse:
        return self._call("post", f"/api/test/orders/{number}/delivered", params={"days_ago": days_ago})


class ShopEasyApi:
    def __init__(self, request: APIRequestContext, token: str | None = None):
        self.request, self.token = request, token
        self.auth, self.products, self.cart = AuthApi(self), ProductsApi(self), CartApi(self)
        self.orders, self.test_support = OrdersApi(self), TestSupportApi(self)

    def with_token(self, token: str) -> "ShopEasyApi":
        return ShopEasyApi(self.request, token)

    def call(self, method: str, path: str, **kwargs) -> APIResponse:
        headers = kwargs.pop("headers", {})
        if self.token:
            headers = {"Authorization": f"Bearer {self.token}", **headers}
        return getattr(self.request, method)(path, headers=headers, **kwargs)
```

Two design choices to notice:

- Methods return the **raw response**, so a test can check any status, including errors.
- `ok(response)` is for **set-up steps**: it fails loudly, with the body, if a step that must work does not. In the test itself, check the status and body yourself so a failure says exactly what was wrong.

## 3. Fixtures: connection, admin, a new customer, data with clean-up

```python
# conftest.py (the API part)
# ---------------------------------------------------------------- API
@pytest.fixture(scope="session")
def api_context(playwright, app_url):
    context = playwright.request.new_context(base_url=app_url, extra_http_headers={"Accept": "application/json"},
                                             timeout=15_000)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def api(api_context) -> ShopEasyApi:
    return ShopEasyApi(api_context)


@pytest.fixture(scope="session")
def admin_api(api) -> ShopEasyApi:
    token = ok(api.auth.login(SETTINGS.admin_email, SETTINGS.admin_password))["token"]
    return api.with_token(token)


@pytest.fixture
def customer(api) -> Customer:
    """A brand-new customer for this test only: no shared accounts, so tests never disturb each other."""
    user = builders.new_user()
    ok(api.auth.register(**user))
    token = ok(api.auth.login(user["email"], user["password"]))["token"]
    return Customer(user["name"], user["email"], user["password"], token, api.with_token(token))


@pytest.fixture
def product_factory(admin_api):
    """make(stock=2, price=6000) creates a product just for this test; it is deleted afterwards."""
    created = []

    def make(**overrides) -> dict:
        product = ok(admin_api.products.create(builders.product(**overrides)))
        created.append(product["id"])
        return product

    yield make
    for product_id in created:
        admin_api.products.delete(product_id)
```

A test now says only what it is about:

```python
def test_cannot_add_more_than_stock(customer, product_factory):
    product = product_factory(stock=2)
    response = customer.api.cart.add(product["id"], 3)
    assert response.status == 409 and response.json()["error"]["message"] == "Only 2 left in stock."
```

## 4. Contracts: JSON Schema


> 💡 **In plain words:** a JSON Schema is a form template: it says which boxes must be filled, with what type of answer. Validating a response against it catches a missing field or a number that suddenly became text.

A schema describes the expected structure: fields, types and required keys. It catches contract changes (a field renamed, a number sent as text) that value checks miss.

ShopEasy's contracts, including the **error contract** every endpoint shares:

```python
# framework/schemas/contracts.py
"""JSON Schemas for ShopEasy API responses: the contract the UI and other clients rely on."""
MONEY = {"type": "number", "minimum": 0}

ERROR = {
    "type": "object", "required": ["error"],
    "properties": {"error": {"type": "object", "required": ["code", "message"],
                             "properties": {"code": {"type": "string"}, "message": {"type": "string"},
                                            "field": {"type": "string"}}}},
}

PRODUCT = {
    "type": "object",
    "required": ["id", "name", "category", "price", "stock", "in_stock", "description", "final_sale"],
    "properties": {
        "id": {"type": "integer"}, "name": {"type": "string", "minLength": 2},
        "category": {"enum": ["Electronics", "Books", "Home", "Clothing"]},
        "price": {"type": "number", "exclusiveMinimum": 0}, "stock": {"type": "integer", "minimum": 0},
        "in_stock": {"type": "boolean"}, "description": {"type": "string"}, "final_sale": {"type": "boolean"},
    },
}

PRODUCT_PAGE = {
    "type": "object", "required": ["items", "total", "page", "pages", "page_size"],
    "properties": {"items": {"type": "array", "items": PRODUCT, "maxItems": 8}, "total": {"type": "integer"},
                   "page": {"type": "integer"}, "pages": {"type": "integer"}, "page_size": {"const": 8}},
}

CART = {
    "type": "object",
    "required": ["items", "item_count", "subtotal", "coupon", "discount", "delivery", "delivery_fee", "total", "cod_available"],
    "properties": {
        "items": {"type": "array", "items": {
            "type": "object", "required": ["product_id", "name", "price", "quantity", "line_total"],
            "properties": {"quantity": {"type": "integer", "minimum": 1, "maximum": 10}}}},
        "subtotal": MONEY, "discount": MONEY, "delivery_fee": MONEY, "total": MONEY,
        "coupon": {"type": ["string", "null"]}, "delivery": {"enum": ["standard", "express"]},
    },
}

ORDER = {
    "type": "object",
    "required": ["number", "status", "subtotal", "discount", "delivery_fee", "total", "items", "shipping",
                 "payment_method", "created_at", "can_cancel", "can_return"],
    "properties": {
        "number": {"type": "string", "pattern": r"^SE-\d{5,}$"},
        "status": {"enum": ["Placed", "Shipped", "Delivered", "Cancelled", "Return requested"]},
        "payment_method": {"enum": ["upi", "card", "netbanking", "cod"]},
        "subtotal": MONEY, "discount": MONEY, "delivery_fee": MONEY, "total": MONEY,
        "items": {"type": "array", "minItems": 1},
        "shipping": {"type": "object", "required": ["full_name", "phone", "address", "city", "state", "pin"]},
    },
}
```

```python
# tests/api/test_contract.py
"""Contract tests: the shape of every response the UI and other clients rely on."""
import pytest
from jsonschema import validate

from framework.api.client import ok
from framework.data import builders
from framework.schemas.contracts import CART, ERROR, ORDER, PRODUCT, PRODUCT_PAGE

pytestmark = [pytest.mark.api, pytest.mark.contract]


def test_product_list_contract(api):
    validate(ok(api.products.list()), PRODUCT_PAGE)


def test_product_contract(api):
    validate(ok(api.products.get(1)), PRODUCT)


def test_cart_contract(customer):
    customer.api.cart.add(1)
    validate(ok(customer.api.cart.get()), CART)


def test_order_contract(customer, product_factory):
    customer.api.cart.add(product_factory()["id"])
    validate(ok(customer.api.orders.place(builders.address() | builders.upi())), ORDER)


@pytest.mark.parametrize("call", [lambda api: api.products.get(999999), lambda api: api.cart.get(),
                                  lambda api: api.auth.login("nobody@shopeasy.test", "x")],
                         ids=["404", "401", "invalid_login"])
def test_every_error_has_the_same_shape(api, call):
    validate(call(api).json(), ERROR)


def test_openapi_documents_the_main_endpoints(api_context):
    spec = ok(api_context.get("/openapi.json"))
    for path in ["/api/auth/login", "/api/products", "/api/cart/items", "/api/orders", "/api/orders/{number}/cancel"]:
        assert path in spec["paths"], f"{path} is missing from the OpenAPI document"
```

The last test reads ShopEasy's own OpenAPI document and checks the main endpoints are documented: if a developer removes or renames one, the contract test says so.

## 5. Tests organised by business rule

Read `tests/api/test_cart_api.py` in the real-time framework: each test is one rule from [requirements.md](../../Real-Time-Project/docs/requirements.md), and boundaries are parametrised:

```python
@pytest.mark.parametrize("price, expected_discount", [(1000.0, 100.0), (1999.0, 199.9), (5000.0, 200.0)],
                         ids=["10_percent", "just_under_cap", "capped_at_200"])
def test_first10_is_10_percent_up_to_200(customer, product_factory, price, expected_discount):
    customer.api.cart.add(product_factory(price=price)["id"], 1)
    cart = ok(customer.api.cart.apply_coupon("first10"))           # codes are not case-sensitive
    assert cart["coupon"] == "FIRST10" and cart["discount"] == expected_discount
    assert cart["total"] == round(price - expected_discount, 2)
```

Run the whole API suite: `pytest -m api -n 4` (about 90 tests in seconds). Then run it against the buggy app: `pytest -m api --bugs-mode`: six deliberate bugs, each caught by a named test.

## 6. OpenAPI (Swagger) specifications

> 💡 **In plain words:** an OpenAPI file is the restaurant's full menu with ingredients: every endpoint, what to send and what comes back. Tools and AI can read it to generate tests.

An **OpenAPI specification** is a machine-readable description of an API: endpoints, methods, parameters, request and response schemas, status codes and auth. Swagger UI turns it into interactive documentation.

ShopEasy publishes its own: the interactive page http://127.0.0.1:8000/docs and the file http://127.0.0.1:8000/openapi.json. (A public example to practise on: the Swagger Petstore, https://petstore3.swagger.io.)

A spec is a perfect input for AI, because it contains exactly the rules a tester needs.

## 7. Generating API tests from a spec with AI

```
ROLE: You are an SDET writing API tests in Python with Pytest and Playwright's APIRequestContext
(sync API).

CONTEXT: Below is part of an OpenAPI 3 specification. Our framework has an `api_context` fixture
(a playwright.request context with base_url set), a client class with one method per endpoint,
and data fixtures that create test data and delete it after the test (yield). Tests must be
independent.

TASK: For the endpoints POST /api/orders, GET /api/orders/{number} and POST /api/orders/{number}/cancel:
1. List test scenarios: positive, negative (missing required fields, wrong types, invalid ids),
   and the status codes declared in the spec.
2. Write Pytest tests using our ShopEasyApi client (framework/api/client.py), including JSON Schema
   validation. Use response.status, response.json(), and the fixtures customer and product_factory.

CONSTRAINTS: Use only status codes and fields defined in the spec. Where the spec does not say
what happens (for example, an invalid type), write the test to record the actual behaviour and mark
it with a comment "# behaviour not in spec: confirm with team". No requests library.
<spec> ... </spec>
```

**From a Postman collection.** If the team already has a collection (Day 33), export it (Collection > Export, v2.1) and give it to the AI with the same context: "Convert these Postman requests and their `pm.test` checks into Pytest tests that use our `client` fixture. Replace `pm.environment.set` chains with fixtures, so every test is independent." The collection's tests tell the AI exactly what to check.

Review the result with the Day 25 checklist, plus API-specific checks:

- It uses the shared request context (with its timeout), not new contexts or another HTTP library.
- Tests do not depend on data created by other tests, and every created item is deleted.
- Status codes in assertions exist in the spec.
- The schema matches the spec, not the AI's guess.

## 8. Hands-on lab (100 min)

### Part A: Your own API layer (55 min)

In your Framework v1 (Day 32), add:

1. `api/client.py` with `CartApi` (get, add, set_quantity, remove, apply_coupon, set_delivery) and `OrdersApi` (place, get, cancel).
2. Fixtures: `api_context`, `admin_api`, `customer` (new per test) and `product_factory` (deletes what it creates).
3. `schemas/contracts.py` with `CART`, `ORDER` and `ERROR`.
4. Eight tests: add and merge quantities; quantity 0 and 11; more than stock; FIRST10 at Rs 1000 and Rs 5000; express delivery; place an order (schema); cancel twice (200, then 409).

Run them with `-n 4`. Then compare your files with the real-time framework's: what did you do differently, and which is easier to read?

### Part B: AI tests from the OpenAPI document (30 min)

Download http://127.0.0.1:8000/openapi.json, give the orders endpoints and your client to an AI with the section 7 prompt, and review the result: invented status codes? Missing clean-up? Wrong field names? Run the good ones; keep a list of what you fixed.

### Part C: Bugs mode (15 min)

```bash
cd Real-Time-Project/shopeasy-playwright-framework
pytest -m api --bugs-mode -q
```

Do your Part A tests catch any of the deliberate bugs? Which ones does the framework catch that yours do not?

## 9. Assignment (due before Day 36)

1. Add `ProductsApi` (admin create, patch, delete) to your client and tests for the product validation rules (price, stock, name, category).
2. Add a contract test for every error your tests produce (they must all match `ERROR`).
3. Write three API tests generated by AI from the OpenAPI document that you had to fix, with a comment on what was wrong in each.

## 10. Quiz

<details><summary>1. Why do the client's methods return the raw response instead of the JSON?</summary>

So a test can check any status and body, including error responses; `ok()` is used only where a step must succeed.

</details>

<details><summary>2. What does the `customer` fixture give each test, and why?</summary>

A brand-new registered customer with a token and the API as that customer, so tests never share a cart or orders.

</details>

<details><summary>3. What does JSON Schema validation catch that value checks may miss?</summary>

Structural contract changes: missing required fields, wrong data types, renamed fields, unexpected nesting.

</details>

<details><summary>4. Why create test data in a fixture with teardown?</summary>

Each test gets its own fresh data and cleans up after itself, so tests are independent and the environment does not fill with junk.

</details>

<details><summary>5. What is an OpenAPI specification?</summary>

A machine-readable description of an API's endpoints, parameters, schemas, status codes and auth, used for documentation, code generation and test generation.

</details>

<details><summary>6. What does an error contract give you?</summary>

Every endpoint reports errors the same way (`code`, `message`, `field`), so clients and tests can rely on it; one schema checks all of them.

</details>

## 11. Interview questions with model answers

<details><summary>1. How have you automated API tests?</summary>

With Pytest and Playwright's `APIRequestContext`: a session fixture for the request context (base URL, headers, timeout), an API client class wrapping endpoints and auth, fixtures for tokens and test data with cleanup, assertions on status, body, headers and response time, JSON Schema validation, parametrised data-driven tests, findings for suspicious behaviour, and reports in CI. The same approach works with Requests or REST Assured.

</details>

<details><summary>2. How do you use AI for API testing?</summary>

I give it the OpenAPI spec and my framework conventions, ask for scenarios and tests, and tell it to use only what the spec defines. I review for invented status codes or fields, wrong libraries, missing cleanup and dependent tests, then run them. It is very effective because the spec is precise input.

</details>

<details><summary>3. What is contract testing?</summary>

Checking that a provider API and its consumers agree on the request and response structure. Schema validation against the OpenAPI spec is a simple form; tools such as Pact do consumer-driven contract testing.

</details>

## 12. Recap

1. A request context fixture, a client and data fixtures turn scripts into a suite.
2. Every test creates and cleans up its own data.
3. Schemas are the contract, for good responses and for errors.
4. Organise tests by business rule; parametrise the boundaries.
5. OpenAPI documents are ideal input for AI-generated tests; review everything.
