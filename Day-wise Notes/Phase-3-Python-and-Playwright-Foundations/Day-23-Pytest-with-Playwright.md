# Day 23: Pytest with Playwright

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Your scripts from Days 19 to 22 work, but they repeat setup code, stop at the first failure and give no report. Pytest fixes all three, and the **pytest-playwright** plugin adds ready-made browser fixtures, command-line options for browsers and debugging, and screenshots, videos and traces of failed tests. Today you turn your ShopEasy scripts into a real test suite.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Test discovery, assertions, fixtures, conftest.py, pytest-playwright fixtures and options, parametrisation, markers, reports |
| Hands-on lab | 85 min | A 15-test ShopEasy suite with fixtures, data-driven tests, markers, three browsers and an HTML report |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Write and run Pytest tests, and understand test discovery.
2. Use fixtures for setup and teardown, shared through `conftest.py`.
3. Use and customise pytest-playwright's `page`, `context` and `browser` fixtures, and run tests in several browsers.
4. Run one test with many data sets using `parametrize`, and group tests with markers.
5. Produce an HTML report with screenshots of failures.

**Before you start.** Day 22 done. `pip install pytest-playwright pytest-html`. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A travel-booking company has 300 automated checks in loose scripts. Some need a logged-in user, some need clean data, some must run with 20 sets of data, and all must run in Chrome and Safari's engine. Pytest with pytest-playwright organises all of it: shared setup in one place, data-driven tests in one line, `--browser webkit` for Safari, smoke tests in 2 minutes, and a report a manager can open.

## 1. First tests and discovery

Pytest finds tests automatically:

- Files named `test_*.py` or `*_test.py`.
- Functions starting with `test_`.
- Classes starting with `Test` (no `__init__` method), with `test_` methods.

```python
# test_basics.py
def add(a, b):
    return a + b

def test_add():
    assert add(2, 3) == 5

def test_price_sorted():
    prices = [7.99, 9.99, 15.99]
    assert prices == sorted(prices)
```

Run:

```bash
pytest                      # all tests
pytest -v                   # verbose: one line per test
pytest test_basics.py       # one file
pytest -k "sorted"          # tests whose name contains "sorted"
pytest -x                   # stop at the first failure
pytest --lf                 # re-run only the last failures
```

Pytest rewrites plain `assert` to show the values on failure:

```
>       assert prices == sorted(prices)
E       assert [15.99, 7.99] == [7.99, 15.99]
```

Two kinds of checks in UI tests: `expect(...)` for anything on the page (it retries, Day 21), and plain `assert` for Python values you have already collected.

## 2. Fixtures

![Fixture lifecycle](../images/d21-fixture.svg)

> 💡 **In plain words:** a fixture is the stage crew in a theatre: it sets up the stage before each scene (open the browser, log in) and clears it afterwards, so the actors (tests) only act.

A fixture provides something a test needs (a browser page, a logged-in user, test data) and cleans it up afterwards. A test asks for a fixture by naming it as a parameter.

```python
import pytest

@pytest.fixture
def order_file(tmp_path):              # tmp_path is a fixture too: a fresh empty folder
    path = tmp_path / "order.csv"
    path.write_text("id,total\n1,32.39\n")
    yield path                         # the test runs here
    print("cleanup runs even if the test failed")

def test_order_file(order_file):
    assert order_file.read_text().startswith("id,total")
```

### Fixture scope

| Scope | Created once per |
| --- | --- |
| `function` (default) | Test |
| `class` | Test class |
| `module` | File |
| `session` | Whole test run |

Use the narrowest scope that is fast enough. Things tests change (a page, a cart) are function-scoped so tests stay independent; things tests only read (configuration, an API token) can be session-scoped.

### `conftest.py`

Fixtures in a file named `conftest.py` are available to all tests in that folder and below, without importing. This is where a framework's shared fixtures live.

## 3. pytest-playwright's fixtures

You do not write browser setup yourself. pytest-playwright provides these fixtures:

| Fixture | Scope | What it gives you |
| --- | --- | --- |
| `page` | function | A new tab in a new context: the one you use most |
| `context` | function | The new browser context behind `page` (cookies, storage) |
| `browser` | session | The running browser, shared by all tests (to make extra contexts) |
| `browser_name` | session | `"chromium"`, `"firefox"` or `"webkit"` |
| `playwright` | session | The Playwright object (`playwright.devices`, `playwright.request`, `playwright.selectors`) |
| `new_context` | function | A function that makes extra contexts which are closed for you |
| `browser_context_args` | session | The options every context is created with: override it to change them |
| `base_url` | session | The site's address, from `--base-url`, or from your own `base_url` fixture (which then replaces the option) |

```python
from playwright.sync_api import Page, expect

def test_title(page: Page):             # a fresh, isolated page, closed after the test
    page.goto("http://127.0.0.1:8000/products")
    expect(page).to_have_title("Products | ShopEasy")
```

Customise them in `conftest.py`:

```python
import pytest
from playwright.sync_api import expect


@pytest.fixture(scope="session")
def base_url():
    return "http://127.0.0.1:8000"              # ShopEasy: now page.goto("/login") and page.goto("/cart") work


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args,             # keep the plugin's own options
            "viewport": {"width": 1366, "height": 900},
            "locale": "en-IN"}


@pytest.fixture(scope="session", autouse=True)
def project_settings(playwright):
    playwright.selectors.set_test_id_attribute("data-testid")   # the default; change it for apps that use another attribute
    expect.set_options(timeout=10_000)                         # assertions retry for 10 s
```

`autouse=True` runs the fixture without any test asking for it.

## 4. Command-line options

pytest-playwright adds options for browsers, watching and evidence:

```bash
pytest --headed                        # show the browser (default: headless)
pytest --slowmo 500                    # wait 500 ms between actions, to watch
pytest --browser firefox               # chromium (default), firefox or webkit
pytest --browser chromium --browser webkit       # every test in both browsers
pytest --browser-channel chrome        # the Google Chrome installed on your computer
pytest --device "iPhone 13"            # emulate a phone (Day 38)
pytest --base-url https://staging.example.com    # fills base_url (unless conftest.py overrides it)
pytest --screenshot only-on-failure    # on, off, only-on-failure
pytest --video retain-on-failure       # on, off, retain-on-failure
pytest --tracing retain-on-failure     # a trace to replay step by step (Day 26)
pytest --output test-results           # where screenshots, videos and traces go (the default)
```

Put the options you always want in `pytest.ini`, so everyone runs the same way:

```ini
[pytest]
addopts = -v --screenshot only-on-failure --tracing retain-on-failure
```

With several `--browser` values, each test runs once per browser, and its name shows which: `test_title[chromium]`, `test_title[webkit]`.

## 5. Parametrisation: data-driven tests

> 💡 **In plain words:** parametrisation is one recipe cooked with different ingredients: the same login test run with 20 username and password pairs, each reported separately.

```python
import pytest
from playwright.sync_api import Page, expect

@pytest.mark.parametrize("email, password, message", [
    ("asha@shopeasy.test", "wrong", "Email or password is incorrect."),
    ("nobody@shopeasy.test", "Passw0rd!", "Email or password is incorrect."),
    ("locked@shopeasy.test", "Passw0rd!", "Your account is locked. Contact support."),
    ("", "Passw0rd!", "Email or password is incorrect."),
])
def test_login_errors(page: Page, email, password, message):
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("login-error")).to_have_text(message)
```

One function, four test runs, four results in the report. Add `ids=["wrong_password", "unknown_email", ...]` for readable names. Combine with Day 17's data reader to load the rows from a CSV file.

## 6. Markers

> 💡 **In plain words:** markers are coloured stickers on tests ("smoke", "slow", "payments"), so you can say "run only the red-sticker tests".

```python
@pytest.mark.smoke
def test_valid_login(page): ...

@pytest.mark.regression
def test_sort_by_price(page): ...

@pytest.mark.skip(reason="Feature not released yet")
def test_save_for_later(page): ...

@pytest.mark.xfail(reason="Known bug BUG-112")
def test_problem_user_cart(page): ...

@pytest.mark.skip_browser("webkit")            # pytest-playwright: not in this browser
def test_chrome_only_download(page): ...

@pytest.mark.only_browser("chromium")          # pytest-playwright: only in this browser
def test_uses_chrome_devtools(page): ...
```

Register custom markers in `pytest.ini` (otherwise Pytest warns):

```ini
[pytest]
markers =
    smoke: quick checks run on every build
    regression: full regression suite
```

Run a group: `pytest -m smoke`, or `pytest -m "regression and not smoke"`.

## 7. Reports and evidence

HTML report with pytest-html:

```bash
pytest --html=reports/report.html --self-contained-html
```

JUnit XML (read by Jenkins and GitHub Actions on Day 53): `pytest --junitxml=reports/junit.xml`.

With `--screenshot only-on-failure`, each failed test leaves a PNG in `test-results/<test name>/`. To show the screenshot inside the HTML report too, add this hook to `conftest.py`:

```python
import base64

import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """When a test fails, embed a full-page screenshot in the HTML report."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html:
            png = item.funcargs["page"].screenshot(full_page=True)
            extras = getattr(report, "extras", [])
            extras.append(pytest_html.extras.image(base64.b64encode(png).decode(), "Screenshot"))
            report.extras = extras
```

The hook runs after the test body but before the `page` fixture is closed, so the page is still there to photograph.

## 8. Hands-on lab: a ShopEasy suite (85 min)

Build this project (the finished version is in [Real-Time-Project/course-labs/day23-pytest-suite](../../Real-Time-Project/course-labs/day23-pytest-suite/)):

```
day23-pytest-suite/
├── conftest.py
├── pytest.ini
├── requirements.txt
└── tests/
    ├── test_login.py
    ├── test_catalog.py
    └── test_cart.py
```

### Step 1: `pytest.ini` and `conftest.py` (20 min)

```ini
[pytest]
testpaths = tests
markers =
    smoke: the most important checks
    regression: everything else
addopts = -v --screenshot only-on-failure
```

```python
"""Day 23: shared fixtures for the ShopEasy suite. ShopEasy must be running on http://127.0.0.1:8000."""
import base64
import os

import pytest
from playwright.sync_api import Page, expect

PASSWORD = "Passw0rd!"


@pytest.fixture(scope="session")
def base_url():
    """pytest-playwright gives this address to every page, so page.goto("/login") works."""
    return os.getenv("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="session", autouse=True)
def assertion_timeout():
    expect.set_options(timeout=7_000)


@pytest.fixture(autouse=True)
def fresh_data(playwright, base_url):
    """Put ShopEasy back to its seed data before EVERY test, so no test depends on another.
    (Simple, but it means tests cannot run in parallel against one app: Day 30 shows the better way.)"""
    request = playwright.request.new_context(base_url=base_url)
    assert request.post("/api/test/reset").ok
    request.dispose()


@pytest.fixture
def logged_in(page: Page) -> Page:
    """A page already logged in as Asha, through the real login form."""
    page.goto("/login")
    page.get_by_label("Email").fill("asha@shopeasy.test")
    page.get_by_label("Password").fill(PASSWORD)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Asha")
    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """When a test fails, put a screenshot inside the HTML report (pytest --html=report.html)."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        html = item.config.pluginmanager.getplugin("html")
        if html:
            png = item.funcargs["page"].screenshot(full_page=True)
            report.extras = getattr(report, "extras", []) + [html.extras.image(base64.b64encode(png).decode(), "Screenshot")]
```

Two design choices to notice:

- `fresh_data` resets ShopEasy before **every** test through its test-support API, so tests do not depend on each other (Asha's cart starts empty every time). It is simple, but it means the suite cannot run in parallel against one app; Day 30 shows how the real-time project solves that with a new customer per test.
- `logged_in` logs in through the form. That is fine for a few tests; Day 27 shows faster ways.

### Step 2: login tests (15 min)

```python
import re

import pytest
from playwright.sync_api import Page, expect

PASSWORD = "Passw0rd!"


@pytest.mark.smoke
def test_valid_login(logged_in: Page):
    expect(logged_in).to_have_url(re.compile(r"/products"))


@pytest.mark.regression
@pytest.mark.parametrize("email, password, message", [
    ("asha@shopeasy.test", "wrong", "Email or password is incorrect."),
    ("nobody@shopeasy.test", PASSWORD, "Email or password is incorrect."),
    ("locked@shopeasy.test", PASSWORD, "Your account is locked. Contact support."),
], ids=["wrong_password", "unknown_email", "locked_account"])
def test_login_errors(page: Page, email, password, message):
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("login-error")).to_have_text(message)


@pytest.mark.regression
def test_protected_page_sends_you_to_login(page: Page):
    page.goto("/cart")
    expect(page).to_have_url(re.compile(r"/login\?next=/cart"))
```

### Step 3: catalogue tests (20 min)

```python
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
```

`to_have_text([])` checks that **no** product is shown, and it waits for the list to update: a neat way to test an empty search.

### Step 4: cart tests (15 min)

```python
import pytest
from playwright.sync_api import Page, expect


def add(page: Page, product: str):
    page.goto(f"/products?q={product}")
    card = page.get_by_test_id("product-card").filter(has_text=product)
    card.get_by_role("button", name="Add to cart").click()
    expect(page.get_by_test_id("toast")).to_have_text(f"{product} added to your cart")


@pytest.mark.smoke
def test_add_to_cart_updates_badge(logged_in: Page):
    add(logged_in, "Wireless Mouse")
    expect(logged_in.get_by_test_id("cart-badge")).to_have_text("1")


@pytest.mark.regression
def test_express_delivery_total(logged_in: Page):
    add(logged_in, "Wireless Mouse")
    logged_in.goto("/cart")
    logged_in.get_by_label("Express").check()
    expect(logged_in.get_by_test_id("summary-total")).to_have_text("Rs 948.00")


@pytest.mark.regression
def test_first10_is_capped_at_200(logged_in: Page):
    add(logged_in, "Noise Cancelling Headphones")
    logged_in.goto("/cart")
    logged_in.get_by_label("Coupon code").fill("FIRST10")
    logged_in.get_by_role("button", name="Apply").click()
    expect(logged_in.get_by_test_id("summary-discount")).to_have_text("- Rs 200.00")
    expect(logged_in.get_by_test_id("summary-total")).to_have_text("Rs 7,799.00")
```

### Step 5: run, report, break (15 min)

```bash
pytest                                                  # 15 passed
pytest -m smoke --headed --slowmo 300                   # watch the smoke tests
pytest -m smoke --browser chromium --browser firefox --browser webkit
pytest --html=reports/report.html --self-contained-html
```

Break `test_express_delivery_total` on purpose (expect `Rs 950.00`). Check the terminal shows expected and received values, a screenshot appears in `test-results/`, and the HTML report shows it.

## 9. Assignment (due before Day 24)

1. Add a `test_checkout.py` with at least 4 tests: a complete UPI order, and a parametrised test for three field errors (phone, PIN code, state) with readable ids.
2. Load the login error cases from a CSV file with your Day 17 data reader instead of the list in `parametrize`.
3. Run the smoke tests in all three browsers with `--video retain-on-failure`, break one, and watch its video.

## 10. Quiz

<details><summary>1. How does Pytest find tests?</summary>

Files named `test_*.py` or `*_test.py`, functions starting with `test_`, and classes starting with `Test`.

</details>

<details><summary>2. What does `yield` do in a fixture?</summary>

Code before `yield` is setup; the yielded value goes to the test; code after `yield` is teardown and runs after the test, even if it failed.

</details>

<details><summary>3. What is `conftest.py` for?</summary>

Sharing fixtures and hooks with all tests in its folder and subfolders, without imports.

</details>

<details><summary>4. What do you get from pytest-playwright's `page` fixture?</summary>

A new tab in a new, isolated browser context, created for the test and closed after it.

</details>

<details><summary>5. How do you run the same tests in Chromium and WebKit?</summary>

`pytest --browser chromium --browser webkit`; each test runs once per browser.

</details>

<details><summary>6. How do you give every context a viewport of 1366 x 900?</summary>

Override the session fixture `browser_context_args` in `conftest.py` and return the plugin's arguments plus `"viewport": {"width": 1366, "height": 900}`.

</details>

<details><summary>7. What is the difference between `skip` and `xfail`?</summary>

`skip` does not run the test. `xfail` runs it and expects it to fail (for a known bug); if it passes, Pytest reports it as XPASS.

</details>

<details><summary>8. Where do failure screenshots go with `--screenshot only-on-failure`?</summary>

Into the output folder, `test-results/` by default, one subfolder per failed test.

</details>

## 11. Interview questions with model answers

<details><summary>1. Why Pytest over unittest?</summary>

Plain `assert` with detailed failure messages, powerful fixtures with scopes, simple parametrisation, markers, and a large plugin ecosystem (pytest-playwright, HTML reports, parallel runs with xdist, reruns, Allure). Less boilerplate than unittest's classes.

</details>

<details><summary>2. How is browser setup handled in your framework?</summary>

pytest-playwright's fixtures: a session-scoped browser, and a new context and page for every test, so tests are isolated and fast. Project settings (base URL, viewport, locale, test-id attribute, assertion timeout) are set once in `conftest.py` by overriding `base_url` and `browser_context_args`. Browser, headed mode and evidence (screenshots, video, traces) are command-line options, fixed in `pytest.ini`.

</details>

<details><summary>3. How do you implement data-driven testing in Pytest?</summary>

With `@pytest.mark.parametrize`, feeding rows from inline lists or external CSV, JSON or Excel files read by a data utility. Each row becomes a separate test in the report.

</details>

<details><summary>4. How do you take a screenshot on failure?</summary>

`--screenshot only-on-failure` saves one per failed test. To embed it in the HTML report, a `pytest_runtest_makereport` hook in `conftest.py` takes `page.screenshot()` when the call phase fails and adds it to the report's extras.

</details>

<details><summary>5. How do you run tests in parallel?</summary>

Install `pytest-xdist` and run `pytest -n 4`. Tests must be independent, each with its own context and data. Day 30 goes further.

</details>

## 12. Recap

1. Pytest finds `test_` files and functions; plain `assert` gives clear failures, `expect` handles the page.
2. Fixtures handle setup and teardown; share them in `conftest.py`.
3. pytest-playwright gives `page`, `context` and `browser`; customise with `base_url` and `browser_context_args`.
4. `parametrize` turns one test into many; markers group tests; `--browser` runs them anywhere.
5. Screenshots, videos and traces of failures, plus HTML reports, make results easy to investigate and share.
