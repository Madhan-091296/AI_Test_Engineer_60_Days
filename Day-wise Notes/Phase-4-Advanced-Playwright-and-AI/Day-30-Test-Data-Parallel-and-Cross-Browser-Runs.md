# Day 30: Test Data, Parallel and Cross-Browser Runs

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

A suite that takes an hour is run once a day; a suite that takes five minutes is run on every change. Today you make your suite fast and trustworthy at the same time: you learn where test data should come from, why shared data is the enemy of parallel runs, and how to run tests on several workers and in several browsers. You convert your Day 24 framework so it runs safely with `pytest -n 4`, and measure the difference.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Kinds of test data, shared versus per-test data, builders and factories with clean-up, resets and why they break parallel runs, pytest-xdist, several browsers, CI sharding |
| Hands-on lab | 90 min | Make the Day 24 framework parallel-safe; measure serial versus parallel; repeat runs |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Choose between seed data, per-test data and mocked data for a test.
2. Create test data through the API with builders and factories, and clean it up.
3. Explain why shared data and resets break parallel runs, and fix them.
4. Run tests in parallel with pytest-xdist and in several browsers.
5. Measure a suite's speed and stability before and after a change.

**Before you start.** Day 29 done. `pip install pytest-xdist pytest-repeat`. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** An e-commerce team's 400-test suite takes 35 minutes, so it runs only at night and bugs are found a day late. Two testers try `-n 8` and half the tests fail at random: they all log in as the same "testuser1" and fight over one cart. After a week of making every test create its own user and data, the suite runs in 6 minutes on every pull request.

## 1. Where test data comes from

> 💡 **In plain words:** test data is the ingredients for a recipe. Shared data is one fridge for the whole office: someone always eats your lunch. Per-test data is a lunchbox with your name on it.

| Kind | Example in ShopEasy | Good for | Risk |
| --- | --- | --- | --- |
| Seed data | The 12 products and 5 users loaded at start | Reading: the catalogue, the locked account | Tests that **change** it disturb each other |
| Per-test data | A new customer and a new product made for one test | Anything that changes state: carts, orders, stock | Must be cleaned up |
| Mocked data | A fake product list from `page.route` (Day 29) | Front-end cases the server rarely gives | Does not prove the server works |
| Files | `login_errors.csv` | Many similar cases (data-driven) | Must stay in step with the app |

Rules:

- **Read seed data, never change it.** A test that adds to Asha's cart, locks an account or buys the last item changes the world for every other test.
- **Create what you change.** A test that places an order creates its own customer and, if stock matters, its own product.
- **Unique values.** Two tests creating "qa@test.com" at the same time collide; add a random part (`uuid4`).
- **Clean up what you create**, even when the test fails (fixture teardown after `yield`).

## 2. Builders and factories

A **builder** makes valid data with sensible defaults; you change only what the test is about. A **factory fixture** creates data in the application, gives it to the test, and deletes it afterwards.

```python
# utils/data_builders.py
"""Test data builders (Day 30): unique, valid data by default; change only what a test is about."""
import uuid


def unique(prefix: str) -> str:
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def new_customer_details() -> dict:
    return {"name": "Parallel Tester", "email": f"qa.{uuid.uuid4().hex[:10]}@shopeasy.test", "password": "Passw0rd!"}


def product(**overrides) -> dict:
    return {"name": unique("Test Lamp"), "category": "Home", "price": 500.0, "stock": 20,
            "description": "Made by a test", "final_sale": False} | overrides
```

```python
# conftest.py (part)
@pytest.fixture
def customer(api) -> dict:
    """A brand-new customer for this test only."""
    details = data_builders.new_customer_details()
    assert api.post("/api/auth/register", data=details).ok
    login = {"email": details["email"], "password": details["password"]}
    details["token"] = api.post("/api/auth/login", data=login).json()["token"]
    return details


@pytest.fixture
def product_factory(api, admin_headers):
    """make(price=..., stock=...) creates a product for this test; every product is deleted afterwards."""
    created = []

    def make(**overrides) -> dict:
        response = api.post("/api/products", data=data_builders.product(**overrides), headers=admin_headers)
        assert response.ok, response.text()
        created.append(response.json()["id"])
        return response.json()

    yield make
    for product_id in created:
        api.delete(f"/api/products/{product_id}", headers=admin_headers)
```

(`api` is a Playwright request context and `admin_headers` holds the admin's token: both are in the full answer below.) A test then says exactly what it needs: `item = product_factory(price=799.0, stock=1)`.

### Why "reset before every test" stops working

The Day 23 and Day 24 suites called `/api/test/reset` before every test. Simple, and fine for one worker. With 4 workers sharing one ShopEasy, worker 2's reset deletes the customer and cart worker 1 is using **in the middle of its test**. Resets belong at the start of a run (or never); per-test data is what makes parallel runs safe. The real-time framework goes one step further: each worker starts **its own** ShopEasy with its own database.

## 3. Parallel runs

> 💡 **In plain words:** parallel testing is opening more checkout counters in a supermarket: the same queue of tests finishes much sooner, as long as the tests don't fight over the same trolley (data).

```bash
pytest -n 4                  # 4 workers with pytest-xdist
pytest -n auto               # one worker per CPU core
pytest -n 4 --dist loadfile  # keep each file's tests on one worker
pytest --durations=10        # find the slowest tests first
```

Each test already has its own context, so Playwright tests parallelise well. What breaks in parallel is **shared data**: two workers using the same account, editing the same order, or expecting a list to have exactly 5 items while another test adds one. Fixes:

- Each test creates its own data (section 2) and cleans it up.
- One test account per worker. pytest-xdist gives every worker a name in the `worker_id` fixture (`"gw0"`, `"gw1"`...; `"master"` without `-n`):

```python
@pytest.fixture(scope="session")
def test_user(worker_id):
    return f"qa_user_{worker_id}"      # qa_user_gw0, qa_user_gw1...
```

- Session-scoped fixtures run once **per worker**, not once in total (each worker logs in once).
- Tests that cannot run in parallel get their own marker and their own run: `pytest -m serial`.

## 4. Several browsers, and splitting work in CI

```bash
pytest --browser chromium --browser firefox --browser webkit -n 4
pytest --browser-channel chrome        # branded Google Chrome
pytest --browser-channel msedge        # Microsoft Edge
```

Run the smoke tests in all browsers on every change and the full regression in one browser, or the full set in all browsers nightly. In CI, one job per browser runs in parallel on separate machines (a "matrix", Day 53), and very large suites are split into shards by folder or marker.

## 5. Hands-on lab: make your framework parallel-safe (90 min)

### Part A: See the problem (15 min)

Run your Day 24 framework (or [course-labs/day24-pom-framework](../../Real-Time-Project/course-labs/day24-pom-framework/)) with `pytest -n 4`. What fails, and why? Then run it serially with `--durations=5` and write down the total time.

### Part B: Fix it (50 min)

Change the framework so that:

1. No test resets the database.
2. Every test gets its own customer through the API, and the browser starts logged in with the session cookie (Day 27).
3. Tests that buy, change stock or need exact prices create their own products with `product_factory`, which deletes them afterwards.
4. The wrong-password login test uses the test's own customer: on a shared account it would lock Asha after five runs, and every later run would fail.

<details><summary>Answer: the parallel-safe framework (key files)</summary>

```python
# conftest.py
"""Day 30: the Day 24 fixtures, made safe for parallel runs (pytest -n 4).

What changed:
- NO reset of the shared database: with 4 workers, one worker's reset would wipe another worker's data mid-test.
- Every test gets its OWN customer (registered and logged in through the API) and, when it needs one, its OWN product,
  which is deleted afterwards. Tests never share an account, a cart or stock.
"""
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils import data_builders
from utils.config_reader import get_config


@pytest.fixture(scope="session")
def config():
    return get_config()


@pytest.fixture(scope="session")
def base_url(config):
    return config["base_url"]


@pytest.fixture(scope="session", autouse=True)
def settings(config):
    expect.set_options(timeout=config["timeout_ms"])


@pytest.fixture(scope="session")
def api(playwright, base_url):
    """One API connection per worker (session fixtures run once PER WORKER with pytest-xdist)."""
    request = playwright.request.new_context(base_url=base_url)
    yield request
    request.dispose()


@pytest.fixture(scope="session")
def admin_headers(api, config):
    admin = config["admin"]
    token = api.post("/api/auth/login", data={"email": admin["email"], "password": admin["password"]}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def customer(api) -> dict:
    """A brand-new customer for this test only."""
    details = data_builders.new_customer_details()
    assert api.post("/api/auth/register", data=details).ok
    details["token"] = api.post("/api/auth/login", data={"email": details["email"], "password": details["password"]}).json()["token"]
    return details


@pytest.fixture
def product_factory(api, admin_headers):
    """make(price=..., stock=...) creates a product for this test; every product is deleted afterwards."""
    created = []

    def make(**overrides) -> dict:
        response = api.post("/api/products", data=data_builders.product(**overrides), headers=admin_headers)
        assert response.ok, response.text()
        created.append(response.json()["id"])
        return response.json()

    yield make
    for product_id in created:
        api.delete(f"/api/products/{product_id}", headers=admin_headers)


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def products(page, customer, base_url) -> ProductsPage:
    """Logged in as this test's own customer (session cookie from the API login), on the products page."""
    page.context.add_cookies([{"name": "session", "value": customer["token"], "url": base_url}])
    return ProductsPage(page).open()
```

```python
# tests/test_shopping.py
import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

CHECKOUT_ERRORS = read_data("checkout_errors.json")


@pytest.mark.regression
@pytest.mark.parametrize("label, reverse", [("Price (low to high)", False), ("Price (high to low)", True)])
def test_sort_by_price(products, label, reverse):
    prices = products.sort_by(label).price_values()
    assert prices == sorted(prices, reverse=reverse), prices


@pytest.mark.smoke
def test_add_two_products(products, product_factory):
    lamp, mug = product_factory(), product_factory()                 # products only this test knows
    products.search(lamp["name"]).add_to_cart(lamp["name"])
    products.search(mug["name"]).add_to_cart(mug["name"])
    expect(products.header.cart_badge).to_have_text("2")
    expect(products.header.open_cart().rows).to_have_count(2)


@pytest.mark.regression
def test_first10_and_express(products, product_factory):
    big = product_factory(price=7999.0)
    cart = products.search(big["name"]).add_to_cart(big["name"]).header.open_cart()
    cart.apply_coupon("FIRST10")
    expect(cart.discount).to_have_text("- Rs 200.00")
    cart.express.check()
    expect(cart.total).to_have_text("Rs 7,948.00")


@pytest.mark.smoke
def test_complete_order(products, product_factory):
    item = product_factory(price=799.0, stock=1)                     # stock 1: nobody else can buy it first
    checkout = products.search(item["name"]).add_to_cart(item["name"]).header.open_cart().checkout()
    order = checkout.fill_address().pay_with_upi().place_order()
    expect(order.confirmation).to_contain_text("is placed")
    expect(order.total).to_have_text("Rs 799.00")


@pytest.mark.regression
@pytest.mark.parametrize("row", CHECKOUT_ERRORS, ids=[r["case"] for r in CHECKOUT_ERRORS])
def test_checkout_field_errors(products, product_factory, row):
    item = product_factory()
    checkout = products.search(item["name"]).add_to_cart(item["name"]).header.open_cart().checkout()
    checkout.fill_address(**{row["field"]: row["value"]}).pay_with_upi()
    checkout.place_order_button.click()
    expect(checkout.error(row["field"])).to_have_text(row["message"])
```

```python
# tests/test_login.py
import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

LOGIN_ERRORS = read_data("login_errors.csv")


@pytest.mark.smoke
def test_customer_can_log_in(login_page, customer):
    products = login_page.login(customer["email"], customer["password"])
    expect(products.header.user_name).to_have_text("Hi, Parallel")


@pytest.mark.regression
@pytest.mark.parametrize("row", LOGIN_ERRORS, ids=[r["case"] for r in LOGIN_ERRORS])
def test_login_errors(login_page, customer, row):
    # "NEW_CUSTOMER": use this test's own account. A wrong password on a SHARED account (Asha) would lock it
    # after five runs, and every later run would fail with "account locked".
    email = customer["email"] if row["email"] == "NEW_CUSTOMER" else row["email"]
    login_page.login(email, row["password"])
    expect(login_page.error).to_have_text(row["message"])
```

The complete project is in [course-labs/day30-parallel-safe](../../Real-Time-Project/course-labs/day30-parallel-safe/).

</details>

### Part C: Measure (25 min)

```bash
pytest -q --durations=3              # serially
pytest -q -n 4                       # 4 workers
pytest -q -n 4 --count 3             # every test 3 times, in parallel: still green?
pytest -q -n 4 -m smoke --browser chromium --browser firefox --browser webkit
```

Results on the reference machine for the same 12 tests:

| Version | Time |
| --- | --- |
| Day 24: reset and form login before every test, serial | 39.9 s |
| Day 30: own customer and products, serial | 18.4 s |
| Day 30: `-n 4` | 8.7 s |
| Day 30: `-n 4 --count 3` (36 runs) | 22.2 s, all passed |

## 6. Assignment (due before Day 31)

1. Add a test that buys the last item of a product (stock 1) and checks the product is then out of stock. Why does it need its own product?
2. Run the real-time framework with `pytest -n 4` and `pytest -n 1` and compare the times. Read `framework/utils/app_server.py`: why can its workers never disturb each other?
3. Write a one-page "test data policy" for your team: seed, per-test, mocked and file data, uniqueness and clean-up.

## 7. Quiz

<details><summary>1. Why must tests not change seed data?</summary>

Seed data is shared by every test. A test that changes it (a cart, a locked account, stock) changes the starting point of other tests, which then fail depending on the order they run in.

</details>

<details><summary>2. What is the difference between a builder and a factory fixture?</summary>

A builder returns valid data with defaults (a dictionary); a factory fixture creates the data in the application, gives it to the test, and deletes it afterwards.

</details>

<details><summary>3. Why does "reset the database before every test" break with `-n 4`?</summary>

All workers share one database: one worker's reset deletes data another worker is using in the middle of its test.

</details>

<details><summary>4. How many times does a session-scoped fixture run with `pytest -n 4`?</summary>

Once per worker, so up to four times.

</details>

<details><summary>5. A test passes alone but fails with `-n 4`. Most likely cause?</summary>

Shared data or state between tests: the same account, record or file used by two workers at once.

</details>

<details><summary>6. Why did the wrong-password test need its own customer?</summary>

Five wrong passwords lock an account. On the shared account Asha, the fifth run would lock her, and every later run would fail with "account locked" instead of "incorrect".

</details>

## 8. Interview questions with model answers

<details><summary>1. How do you speed up a slow UI suite?</summary>

Reuse login state, run in parallel, block unneeded resources, create test data through APIs instead of the UI, mock slow third parties, move checks down the pyramid to API or unit level, and remove duplicate tests. Measure with `--durations` before and after.

</details>

<details><summary>2. How do you make tests safe to run in parallel?</summary>

Every test gets its own context (Playwright does this) and its own data: created per test through the API and cleaned up, with a separate account per worker when needed. No shared files or global state. I prove it with repeated parallel runs.

</details>

<details><summary>3. How do you manage test data in your framework?</summary>

Seed data for reading only; per-test data created through the API with builders and factory fixtures that clean up after themselves; unique values for anything that must be unique; mocks for front-end edge cases; data files for data-driven tests. No test depends on another test's data, so the suite runs in any order and in parallel.

</details>

## 9. Recap

1. Read seed data; create what you change; make it unique; clean it up.
2. Builders give valid data by default; factory fixtures create and delete it.
3. Resets and shared accounts break parallel runs.
4. `pytest -n 4` and several `--browser` options make the suite fast and broad.
5. Measure before and after: time, and stability under repeated parallel runs.
