# Day 24: Page Object Model and Framework Design

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

When the login page changes, you want to fix one file, not fifty tests. The Page Object Model (POM) makes that possible. Today you restructure your Day 23 suite into a proper framework for ShopEasy: page objects, a small base class, a header component, configuration, test-data files and logging. This skeleton grows into your Day 32 framework, and it has the same shape as the [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md).

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | POM, Playwright-style page objects, components, framework layers, config, logging, data-driven tests, design rules |
| Hands-on lab | 90 min | Build the ShopEasy framework skeleton (12 tests); Phase 3 review |
| Recap | 15 min | Phase 3 recap |

**Learning objectives.** After today you can:

1. Explain the Page Object Model and why it reduces maintenance.
2. Write Playwright page classes that hold locators and expose business actions.
3. Put repeated parts of the screen (the header) in components.
4. Organise a framework into clear folders with config, utilities, data and logging.
5. Write clean, data-driven tests on top of page objects.

**Before you start.** Day 23 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** An online grocery shop's designers rename the login button and move the cart icon. In a badly organised suite, 80 tests fail and someone spends a day fixing them. In a suite built with the Page Object Model, you change two lines in two files. That is the difference between automation that lasts years and automation that gets abandoned.

## 1. The Page Object Model

> 💡 **In plain words:** a page object is a TV remote for one page: the test presses "login(user, password)", and only the remote knows which wires (locators) are inside. If the wiring changes, you fix the remote, not every test.

**Without POM**, every test contains locators:

```python
page.get_by_label("Email").fill("asha@shopeasy.test")   # in 40 tests
```

If the label changes, 40 tests break.

**With POM**, each page is a class that owns its locators and offers actions:

```python
LoginPage(page).open().login("asha@shopeasy.test", "Passw0rd!")
```

If the label changes, you fix one line in `LoginPage`.

Rules for Playwright page objects:

1. **Locators are created once, in `__init__`.** Playwright locators are lazy (they search when used), so this is safe and cheap.
2. **Methods describe user actions** (`login`, `add_to_cart`, `sort_by`), not clicks.
3. **Methods that move to another page return that page's object** (fluent navigation).
4. **Page objects do not decide pass or fail; tests do.** Pages expose locators and values, and tests check them with `expect`.
5. **Repeated parts of the screen are components** (a header, a menu, a date picker), written once and used by many pages.
6. **No waiting code.** Playwright already waits before actions and `expect` retries, so a Playwright `BasePage` stays small.

## 2. Framework layers

![Framework layers](../images/d22-framework-layers.svg)

> 💡 **In plain words:** a framework is a well-organised kitchen: ingredients in one place (test data), tools in another (utilities), recipes (tests) separate from the appliances (page objects). Anyone can find anything.

```
day24-pom-framework/
├── config/config.json         # base URL, timeout, user emails (passwords from environment variables)
├── data/
│   ├── login_errors.csv       # data-driven test cases
│   └── checkout_errors.json
├── pages/
│   ├── base_page.py           # what every page shares
│   ├── components.py          # Header: cart link, badge, user name, log out
│   ├── login_page.py
│   ├── products_page.py
│   ├── cart_page.py
│   ├── checkout_page.py
│   └── order_page.py
├── utils/
│   ├── config_reader.py
│   ├── data_reader.py         # from Day 17
│   └── logger.py
├── tests/
│   ├── test_login.py
│   └── test_shopping.py
├── conftest.py                # base_url, fresh data, ready-made pages
├── pytest.ini
└── requirements.txt
```

| Layer | Responsibility |
| --- | --- |
| Tests | What to check: business scenarios and `expect` assertions |
| Pages and components | How to use each screen: locators and actions |
| Base page | What every page shares: the `page`, the header, a logger, `open()` |
| Utilities | Config, data, logging |
| Fixtures (`conftest.py`) | Settings for every test, fresh data, ready-made pages |

## 3. The code

The complete project is in [Real-Time-Project/course-labs/day24-pom-framework](../../Real-Time-Project/course-labs/day24-pom-framework/). Read it file by file:

### `config/config.json`

```json
{
  "base_url": "http://127.0.0.1:8000",
  "timeout_ms": 7000,
  "customer": {"email": "asha@shopeasy.test"},
  "admin": {"email": "admin@shopeasy.test"}
}
```

### `utils/config_reader.py`

```python
"""Read config/config.json once; environment variables win (BASE_URL, CUSTOMER_PASSWORD, ADMIN_PASSWORD)."""
import json
import os
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@cache
def get_config() -> dict:
    config = json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))
    config["base_url"] = os.getenv("BASE_URL", config["base_url"])
    # practice passwords; in a real project they come only from environment variables or a vault
    config["customer"]["password"] = os.getenv("CUSTOMER_PASSWORD", "Passw0rd!")
    config["admin"]["password"] = os.getenv("ADMIN_PASSWORD", "Admin@123")
    return config
```

`@cache` reads the file once, however many pages ask for it. Passwords come from environment variables when they are set.

### `pages/base_page.py`

```python
"""What every page shares: the Playwright page, the header, a logger and open().
No wait helpers: Playwright waits before every action and expect() retries."""
from playwright.sync_api import Page

from pages.components import Header
from utils.logger import get_logger


class BasePage:
    PATH = "/"

    def __init__(self, page: Page):
        self.page = page
        self.header = Header(page)
        self.toast = page.get_by_test_id("toast")
        self.log = get_logger(type(self).__name__)

    def open(self):
        self.log.info("open %s", self.PATH)
        self.page.goto(self.PATH)
        return self
```

### `pages/components.py`

```python
"""The header is on every page: a component, written once."""
from playwright.sync_api import Page


class Header:
    def __init__(self, page: Page):
        self.page = page
        self.cart_link = page.get_by_test_id("cart-link")
        self.cart_badge = page.get_by_test_id("cart-badge")
        self.user_name = page.get_by_test_id("user-name")
        self.logout_button = page.get_by_role("button", name="Log out")

    def open_cart(self):
        from pages.cart_page import CartPage
        self.cart_link.click()
        return CartPage(self.page)
```

### `pages/login_page.py`

```python
from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    def __init__(self, page):
        super().__init__(page)
        self.email = page.get_by_label("Email")
        self.password = page.get_by_label("Password")
        self.submit = page.get_by_role("button", name="Log in")
        self.error = page.get_by_test_id("login-error")

    def login(self, email: str, password: str):
        self.log.info("log in as %s", email)
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()
        from pages.products_page import ProductsPage
        return ProductsPage(self.page)
```

### `pages/products_page.py`

```python
import re

from playwright.sync_api import expect

from pages.base_page import BasePage


class ProductsPage(BasePage):
    PATH = "/products"

    def __init__(self, page):
        super().__init__(page)
        self.search_box = page.get_by_label("Search products")
        self.search_button = page.get_by_role("button", name="Search")
        self.sort = page.get_by_label("Sort by")
        self.cards = page.get_by_test_id("product-card")
        self.names = page.get_by_test_id("product-name")
        self.prices = page.get_by_test_id("product-price")
        self.result_count = page.get_by_test_id("result-count")
        self.loading = page.get_by_test_id("loading")

    def open(self):
        super().open()
        return self.wait_for_results()

    def wait_for_results(self):
        expect(self.loading).to_be_hidden()
        expect(self.result_count).to_have_text(re.compile(r"^\d+ products?$"))
        return self

    def search(self, text: str):
        self.log.info("search %r", text)
        self.search_box.fill(text)
        self.search_button.click()
        return self.wait_for_results()

    def sort_by(self, label: str):
        self.sort.select_option(label=label)
        return self.wait_for_results()

    def card(self, name: str):
        return self.cards.filter(has=self.page.get_by_role("heading", name=name, exact=True))

    def add_to_cart(self, name: str):
        self.log.info("add %r", name)
        self.card(name).get_by_role("button", name="Add to cart").click()
        return self

    def price_values(self) -> list[float]:
        return [float(t.replace("Rs", "").replace(",", "")) for t in self.prices.all_inner_texts()]
```

`wait_for_results()` is the page object's job: tests never need to know that the list is drawn after an API call. It uses `expect` to **wait**, not to judge the test: "the list has finished loading" is a precondition for every check, not a check of its own. Rule 4 is about business results (totals, messages, counts), which stay in the tests.

### `pages/cart_page.py`

```python
from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "/cart"

    def __init__(self, page):
        super().__init__(page)
        self.rows = page.get_by_test_id("cart-row")
        self.empty = page.get_by_test_id("cart-empty")
        self.coupon = page.get_by_label("Coupon code")
        self.coupon_message = page.get_by_test_id("coupon-message")
        self.express = page.get_by_label("Express")
        self.discount = page.get_by_test_id("summary-discount")
        self.delivery = page.get_by_test_id("summary-delivery")
        self.total = page.get_by_test_id("summary-total")
        self.checkout_link = page.get_by_role("link", name="Proceed to checkout")

    def apply_coupon(self, code: str):
        self.coupon.fill(code)
        self.page.get_by_role("button", name="Apply").click()
        return self

    def remove(self, name: str):
        self.page.once("dialog", lambda dialog: dialog.accept())     # "Remove X from your cart?"
        self.page.get_by_role("button", name=f"Remove {name}").click()
        return self

    def checkout(self):
        from pages.checkout_page import CheckoutPage
        self.checkout_link.click()
        return CheckoutPage(self.page)
```

`remove()` answers the browser's confirm dialog inside the page object, so tests just say `cart.remove("Clean Code")`.

### `pages/checkout_page.py`

```python
from pages.base_page import BasePage

ADDRESS = {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
           "pin": "560001", "state": "Karnataka"}
LABELS = {"full_name": "Full name", "phone": "Mobile number", "address": "Address", "city": "City", "pin": "PIN code"}


class CheckoutPage(BasePage):
    PATH = "/checkout"

    def __init__(self, page):
        super().__init__(page)
        self.state = page.get_by_label("State")
        self.upi_id = page.get_by_label("UPI ID")
        self.place_order_button = page.get_by_role("button", name="Place order")

    def error(self, field: str):
        return self.page.get_by_test_id(f"error-{field}")

    def fill_address(self, **changes):
        details = ADDRESS | changes                  # valid by default; change only what the test is about
        for field, label in LABELS.items():
            self.page.get_by_label(label, exact=True).fill(details[field])
        self.state.select_option(details["state"])
        return self

    def pay_with_upi(self, upi_id: str = "asha@okbank"):
        self.page.get_by_role("radio", name="UPI").check()
        self.upi_id.fill(upi_id)
        return self

    def place_order(self):
        self.place_order_button.click()
        from pages.order_page import OrderPage
        return OrderPage(self.page)
```

`fill_address(**changes)` fills a valid address and changes only what you pass, such as `fill_address(pin="060001")`: a test says only what it is about.

### `pages/order_page.py`

```python
from pages.base_page import BasePage


class OrderPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.confirmation = page.get_by_test_id("order-confirmation")
        self.number = page.get_by_test_id("order-number")
        self.status = page.get_by_test_id("order-status")
        self.total = page.get_by_test_id("order-total")
```

### `conftest.py`

```python
"""Day 24: fixtures for the page-object framework. ShopEasy must be running (see config/config.json)."""
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.products_page import ProductsPage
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


@pytest.fixture(autouse=True)
def fresh_data(playwright, base_url):
    """Seed data before every test (simple; Day 30 replaces this with data per test)."""
    request = playwright.request.new_context(base_url=base_url)
    assert request.post("/api/test/reset").ok
    request.dispose()


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def products(login_page, config) -> ProductsPage:
    """Logged in as the customer, on the products page."""
    customer = config["customer"]
    return login_page.login(customer["email"], customer["password"]).wait_for_results()
```

### `data/login_errors.csv`

```
case,email,password,message
wrong_password,asha@shopeasy.test,wrong,Email or password is incorrect.
unknown_email,nobody@shopeasy.test,Passw0rd!,Email or password is incorrect.
locked_account,locked@shopeasy.test,Passw0rd!,Your account is locked. Contact support.
```

### `data/checkout_errors.json`

```json
[
  {"case": "bad_phone", "field": "phone", "value": "5876543210", "message": "Enter a 10-digit mobile number starting with 6, 7, 8 or 9."},
  {"case": "pin_starts_with_0", "field": "pin", "value": "060001", "message": "PIN code must be 6 digits and cannot start with 0."},
  {"case": "short_address", "field": "address", "value": "12", "message": "Address must be 5 to 200 characters."}
]
```

### `tests/test_login.py`

```python
import pytest
from playwright.sync_api import expect

from utils.data_reader import read_data

LOGIN_ERRORS = read_data("login_errors.csv")


@pytest.mark.smoke
def test_customer_can_log_in(products):
    expect(products.header.user_name).to_have_text("Hi, Asha")


@pytest.mark.regression
@pytest.mark.parametrize("row", LOGIN_ERRORS, ids=[r["case"] for r in LOGIN_ERRORS])
def test_login_errors(login_page, row):
    login_page.login(row["email"], row["password"])
    expect(login_page.error).to_have_text(row["message"])
```

### `tests/test_shopping.py`

```python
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
def test_add_two_products(products):
    products.search("mouse").add_to_cart("Wireless Mouse")
    expect(products.toast).to_have_text("Wireless Mouse added to your cart")
    products.search("clean code").add_to_cart("Clean Code")
    expect(products.header.cart_badge).to_have_text("2")
    cart = products.header.open_cart()
    expect(cart.rows).to_have_count(2)


@pytest.mark.regression
def test_first10_and_express(products):
    cart = products.search("headphones").add_to_cart("Noise Cancelling Headphones").header.open_cart()
    cart.apply_coupon("FIRST10")
    expect(cart.discount).to_have_text("- Rs 200.00")
    cart.express.check()
    expect(cart.total).to_have_text("Rs 7,948.00")


@pytest.mark.smoke
def test_complete_order(products):
    checkout = products.search("mouse").add_to_cart("Wireless Mouse").header.open_cart().checkout()
    order = checkout.fill_address().pay_with_upi().place_order()
    expect(order.confirmation).to_contain_text("is placed")
    expect(order.status).to_have_text("Placed")
    expect(order.total).to_have_text("Rs 799.00")


@pytest.mark.regression
@pytest.mark.parametrize("row", CHECKOUT_ERRORS, ids=[r["case"] for r in CHECKOUT_ERRORS])
def test_checkout_field_errors(products, row):
    checkout = products.search("mouse").add_to_cart("Wireless Mouse").header.open_cart().checkout()
    checkout.fill_address(**{row["field"]: row["value"]}).pay_with_upi()
    checkout.place_order_button.click()
    expect(checkout.error(row["field"])).to_have_text(row["message"])
```

Notice how the tests read like the test cases from Day 10. That is the goal.

## 4. Should page objects expose locators?

Two styles exist, and you will see both in real teams:

| Style | Test code | Good | Watch out |
| --- | --- | --- | --- |
| Pages expose locators; tests use `expect` | `expect(cart.total).to_have_text("Rs 948.00")` | Assertions keep Playwright's retrying; one place for locators | Tests know a little about the page's parts |
| Pages return values; tests use `assert` | `assert cart.total_text() == "Rs 948.00"` | Tests know nothing about locators | `total_text()` reads once: no retry, flakier |

This course uses the first style, which is what the Playwright documentation recommends. Use the second only for computed values (a list of prices, a parsed total), and make sure the page has finished loading first, as `ProductsPage.price_values()` does: it is called only after `wait_for_results()`.

## 5. Design rules

- **DRY** (don't repeat yourself): shared code in pages, components, fixtures and utilities.
- **One reason to change** per file: locators change pages; business rules change tests.
- **No hard-coded URLs, waits or credentials in tests.** Config, fixtures and environment variables.
- **Independent tests:** each creates what it needs; any test can run alone or in parallel.
- **Readable names:** `test_checkout_fails_without_postal_code`.
- **No assertions in pages, no locators in tests.**

## 6. Hands-on lab: build the skeleton (90 min)

1. Create the folder structure and `pytest.ini` (10 min).
2. Add config, logger and your Day 17 data reader (15 min).
3. Write `BasePage`, the `Header` component and the page classes (30 min).
4. Move your Day 23 tests onto the page objects; add the checkout tests (25 min).
5. Run `pytest --html=reports/report.html --self-contained-html` and read `reports/test_run.log` (10 min). Expected: 12 passed.

Run from the project root so the imports work (an empty `__init__.py` in `pages/`, `utils/` and `tests/`).

Then **break it on purpose**: in DevTools nothing changes, so change the code instead. Rename the label in `LoginPage` from "Email" to "E-mail" and run: how many tests fail, and how many lines do you fix? Then compare your framework with the [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md): which ideas does it add (API layer, data builders, a new customer per test)? You will add those in Phase 4.

## 7. Phase 3 review

Short test (30 minutes, in the next session): Python basics, collections and functions, OOP and files, HTML and the DOM, DevTools, locators, auto-waiting and assertions, tricky elements, Pytest and pytest-playwright, POM. The paper with an answer key is in [Phase-3-Test.md](Phase-3-Test.md).

## 8. Quiz

<details><summary>1. What problem does POM solve?</summary>

Duplication of locators and actions across tests; with POM, a UI change is fixed in one page class.

</details>

<details><summary>2. Why is it safe to create Playwright locators in a page's `__init__`?</summary>

Locators are lazy: creating one does not search the page. Playwright searches each time the locator is used, so it always finds the current element.

</details>

<details><summary>3. Why does `login()` return a `ProductsPage`?</summary>

Because a successful login moves to the products page; returning its object allows fluent, readable navigation.

</details>

<details><summary>4. Why does a Playwright BasePage need no wait or click helpers?</summary>

No wait helpers: actions auto-wait and `expect` retries. No click helpers either: `locator.click()` is already one line with waiting built in, so a wrapper adds nothing. It only holds what every page shares, such as the page, the header, a logger and `open()`.

</details>

<details><summary>5. What is a component, and when do you make one?</summary>

A class for a part of the screen that appears on several pages, such as a header or a menu. Make one as soon as two pages need the same part.

</details>

<details><summary>6. How do you run the same tests against a staging URL?</summary>

Override the config with an environment variable, for example `BASE_URL=https://staging.example.com pytest`.

</details>

## 9. Interview questions with model answers

<details><summary>1. Explain your automation framework.</summary>

A Pytest and Playwright framework using the Page Object Model. Tests call page objects and check results with `expect`; pages hold user-facing locators and business actions, with shared parts such as the header in components. Config and test data are external (JSON, CSV, Excel) with environment variable overrides; pytest-playwright fixtures give each test an isolated context, customised in `conftest.py` (base URL, viewport, test-id attribute); logging, HTML reports with failure screenshots, traces; markers for smoke and regression; it runs in CI. Then describe the folder structure briefly.

</details>

<details><summary>2. Do you put assertions in page objects?</summary>

No. Pages expose locators and actions; tests decide what is correct. That keeps pages reusable for positive and negative tests, and keeps `expect`'s retry in the test.

</details>

<details><summary>3. How do you make a framework easy to maintain?</summary>

Locators only in page objects and components, no hard-coded data or waits, clear naming, independent tests, code reviews, and removing flaky or obsolete tests quickly.

</details>

## 10. Phase 3 recap

1. Python basics, OOP and files are the foundation of every framework.
2. Good locators are user-facing: role and name, label, text, test id; XPath last.
3. Playwright waits before actions and `expect` retries: no sleeps.
4. Pytest with pytest-playwright gives isolated pages, fixtures, parametrisation, markers, browsers and reports.
5. POM puts locators in one place; tests read like test cases.
