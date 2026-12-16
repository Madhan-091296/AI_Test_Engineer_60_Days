# Day 27: Browser Contexts, Authentication and Roles

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Most of an application is behind a login, and many features involve more than one person: a customer and an admin, a buyer and a seller. Today you use Playwright's **browser contexts** to run several users at once, and three ways to start a test already logged in: through the UI once with a saved **storage state**, through the **API** with a session cookie, and per role. You also learn the security rules for login files.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Browser, context and page; context options; storage state; logging in through the API; roles; several users at once; security of auth files |
| Hands-on lab | 90 min | Six tests on ShopEasy: saved admin login, API-logged-in customer, logged-out visitor, two customers, customer and admin together |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain browser, context and page, and why a context per test keeps tests isolated.
2. Set context options for the whole suite or for one test.
3. Log in once through the UI, save the storage state, and start other contexts from it.
4. Log in through the API and give the browser the session, so tests skip the login form.
5. Test features with several users and roles at once, and keep login files safe.

**Before you start.** Day 26 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A marketplace's 600 tests each logged in through the UI, which took a third of the run, and its most important flows (a seller lists an item, a buyer orders it, the seller ships it) were never tested end to end because "a test can only be one person". With contexts, a saved login per role and API logins, the suite became 35% faster and the buyer-seller journeys are tested every night.

## 1. Browser, context and page

![Browser, context, page](../images/d26-browser-context-page.svg)

> 💡 **In plain words:** the **browser** is a block of flats, a **context** is one private flat inside it with its own keys and cookies, and a **page** is a room (a tab). Two contexts are two people who do not share logins.

```
Browser (one Chromium process)
 ├── Context A (like a fresh incognito profile: own cookies, storage)
 │    ├── Page 1 (tab)
 │    └── Page 2 (tab)
 └── Context B (another isolated user)
      └── Page 1
```

Day 19 introduced these three objects. pytest-playwright gives every test a **new context and page**, so tests are isolated without starting a new browser each time. That is a big reason Playwright is fast.

Contexts you create yourself are yours to close (`context.close()`). The `new_context` fixture creates contexts that are closed for you.

Real uses: a buyer and a seller in a marketplace, an admin approving what a customer submitted, two people in a chat, the same user on two devices.

## 2. Context options

A context is created with options. Set them for every test by overriding `browser_context_args` (Day 23):

```python
# conftest.py
import pytest

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1366, "height": 900},
        "locale": "en-IN",
        "timezone_id": "Asia/Kolkata",
    }
```

For one test only, use pytest-playwright's marker:

```python
@pytest.mark.browser_context_args(locale="de-DE", timezone_id="Europe/Berlin")
def test_german_prices(page):
    ...
```

Or create the context yourself with `browser.new_context(...)` when a test needs special options, as in the sections below.

## 3. Three ways to start logged in

![Saved login](../images/d26-auth-state.svg)

> 💡 **In plain words:** saved login is a cinema wristband: you show your ticket once at the entrance, then walk in and out all day without queuing again.

| Way | How | Good for |
| --- | --- | --- |
| Through the UI, every test | Fill the login form in each test | Only the login tests themselves |
| Through the UI **once**, saved storage state | A session fixture logs in, `context.storage_state(path=...)`, other contexts start from the file | Roles with fixed accounts (admin) |
| Through the **API** | `POST /api/auth/login`, then put the session into the browser | Fresh users per test; fastest |

### Way 2: log in once and save the storage state

A browser's **storage state** is its cookies and local storage, saved as JSON. ShopEasy keeps the login in a cookie called `session`. Log in once per run, save the state, and start every admin context from it:

```python
@pytest.fixture(scope="session")
def admin_state(browser: Browser, base_url, tmp_path_factory) -> str:
    context = browser.new_context(base_url=base_url)
    page = context.new_page()
    page.goto("/login")
    page.get_by_label("Email").fill(ADMIN[0])
    page.get_by_label("Password").fill(ADMIN[1])
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Store")
    path = tmp_path_factory.mktemp("auth") / "admin.json"
    context.storage_state(path=path)              # cookies + local storage, as JSON
    context.close()
    return str(path)


@pytest.fixture
def admin_page(browser: Browser, admin_state, base_url):
    context = browser.new_context(storage_state=admin_state, base_url=base_url)   # starts logged in
    yield context.new_page()
    context.close()
```

Wait for something the user sees after logging in (the header's "Hi, Store"), not for a URL. In the real-time project, waiting for `**/products` here was **flaky**: the products page adds `?q=...&sort=...` to its address a moment later, so the pattern matched only sometimes.

### Way 3: log in through the API

The fastest: no login page at all. Call the login API, take the token, and give the browser ShopEasy's session cookie:

```python
@pytest.fixture
def new_customer(api) -> dict:
    email = f"day27.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Day Seven", "email": email, "password": PASSWORD}).ok
    token = api.post("/api/auth/login", data={"email": email, "password": PASSWORD}).json()["token"]
    return {"email": email, "token": token}


@pytest.fixture
def customer_page(page, new_customer, base_url):
    page.context.add_cookies([{"name": "session", "value": new_customer["token"], "url": base_url}])
    return page
```

Each test gets a **brand-new customer**: no test can disturb another's cart or orders, so tests can run in any order and in parallel (Day 30). This is how the real-time framework's `customer` and `customer_page` fixtures work. (Other applications use other mechanisms, such as a token in local storage; then you save a storage state from an API request context, or set local storage with a small script. Ask the developers how the app keeps its login.)

## 4. Roles and several users at once

```python
def test_admin_and_customer_together(admin_page, customer_page):
    """A customer cannot open the admin page; the admin can. Same browser, separate contexts."""
    customer_page.goto("/admin")
    expect(customer_page.get_by_test_id("forbidden")).to_be_visible()
    admin_page.goto("/admin")
    expect(admin_page.get_by_test_id("admin-product-row")).to_have_count(12)
```

Two things in one test: an **access control** check (REQ-ADMIN-01: customers get "You do not have permission"), and two roles side by side. The real-time framework goes further: in `test_admin_ships_an_order_and_the_customer_sees_it` the admin marks an order Shipped in one context, and the customer sees "Shipped" in another.

## 5. Rules for login files and sessions

- **Never commit storage state files.** They are live keys: anyone with the file is that user until the session ends. Write them to a temporary folder (`tmp_path_factory`) or a folder in `.gitignore` (`.auth/`).
- **Create them at the start of every run.** Sessions expire (ShopEasy: 8 hours).
- **Keep a few real login tests** with a clean context: the saved state skips the login form, so the form itself still needs its own tests.
- **Logout must end the session on the server** (REQ-AUTH-04): after logging out, the old cookie or state must stop working. That is a security test worth writing (assignment).

## 6. Hands-on lab (90 min)

Build [course-labs/day27-contexts-and-login](../../Real-Time-Project/course-labs/day27-contexts-and-login/) yourself, then compare.

### Part A: Fixtures (35 min)

Write `conftest.py` with `base_url`, a session fixture that resets ShopEasy once per run, an API request context, `admin_state` and `admin_page` (way 2), and `new_customer` and `customer_page` (way 3).

### Part B: Six tests (40 min)

1. The saved state file contains the `session` cookie.
2. The admin starts logged in and can open /admin.
3. The API-logged-in customer's profile shows their email.
4. A brand-new context (logged out) opening /orders is sent to `/login?next=/orders`.
5. Two customers in two contexts: one adds a mouse, the other's badge stays hidden.
6. Customer and admin together on /admin.

<details><summary>Answer: the complete lab</summary>

```python
"""Day 27: three ways to be logged in, and two users at once. ShopEasy must run on http://127.0.0.1:8000."""
import json
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import Browser, expect

ADMIN = ("admin@shopeasy.test", "Admin@123")
PASSWORD = "Passw0rd!"


@pytest.fixture(scope="session")
def base_url():
    return "http://127.0.0.1:8000"


@pytest.fixture(scope="session", autouse=True)
def fresh_data(playwright, base_url):
    """Seed data once per run. Each test below uses its OWN new customer, so tests do not disturb each other."""
    request = playwright.request.new_context(base_url=base_url)
    assert request.post("/api/test/reset").ok
    request.dispose()


@pytest.fixture(scope="session")
def api(playwright, base_url):
    request = playwright.request.new_context(base_url=base_url)
    yield request
    request.dispose()


# ---- Way 2 (section 3): log in through the UI ONCE, save the storage state, reuse it everywhere
@pytest.fixture(scope="session")
def admin_state(browser: Browser, base_url, tmp_path_factory) -> str:
    context = browser.new_context(base_url=base_url)
    page = context.new_page()
    page.goto("/login")
    page.get_by_label("Email").fill(ADMIN[0])
    page.get_by_label("Password").fill(ADMIN[1])
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Store")
    path = tmp_path_factory.mktemp("auth") / "admin.json"
    context.storage_state(path=path)              # cookies + local storage, as JSON
    context.close()
    return str(path)


@pytest.fixture
def admin_page(browser: Browser, admin_state, base_url):
    context = browser.new_context(storage_state=admin_state, base_url=base_url)   # starts logged in
    yield context.new_page()
    context.close()


# ---- Way 3 (section 3): log in through the API (no browser) and give the browser the session cookie
@pytest.fixture
def new_customer(api) -> dict:
    email = f"day27.{uuid.uuid4().hex[:8]}@shopeasy.test"
    assert api.post("/api/auth/register", data={"name": "Day Seven", "email": email, "password": PASSWORD}).ok
    token = api.post("/api/auth/login", data={"email": email, "password": PASSWORD}).json()["token"]
    return {"email": email, "token": token}


@pytest.fixture
def customer_page(page, new_customer, base_url):
    page.context.add_cookies([{"name": "session", "value": new_customer["token"], "url": base_url}])
    return page


def saved_cookie_names(path: str) -> list[str]:
    return [c["name"] for c in json.loads(Path(path).read_text(encoding="utf-8"))["cookies"]]
```

```python
import uuid

import pytest
from playwright.sync_api import Browser, expect

from conftest import saved_cookie_names


def test_saved_state_holds_the_session_cookie(admin_state):
    assert "session" in saved_cookie_names(admin_state)


def test_admin_starts_logged_in(admin_page):
    admin_page.goto("/admin")
    expect(admin_page.get_by_role("heading", name="Admin", level=1)).to_be_visible()


def test_customer_logged_in_through_the_api(customer_page, new_customer):
    customer_page.goto("/profile")
    expect(customer_page.get_by_test_id("profile-email")).to_have_text(new_customer["email"])


def test_logged_out_visitor_is_sent_to_login(page, base_url):
    page.goto("/orders")                                   # a brand-new context: no cookies at all
    expect(page).to_have_url(f"{base_url}/login?next=/orders")


def test_two_customers_have_separate_carts(browser: Browser, api, base_url):
    """Two people at the same time = two contexts in one browser."""
    pages = []
    for _ in range(2):
        email = f"day27.{uuid.uuid4().hex[:8]}@shopeasy.test"
        api.post("/api/auth/register", data={"name": "Two Users", "email": email, "password": "Passw0rd!"})
        token = api.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]
        context = browser.new_context(base_url=base_url)
        context.add_cookies([{"name": "session", "value": token, "url": base_url}])
        pages.append(context.new_page())
    first, second = pages
    first.goto("/products?q=mouse")
    first.get_by_role("button", name="Add to cart").click()
    expect(first.get_by_test_id("cart-badge")).to_have_text("1")
    second.goto("/products")
    expect(second.get_by_test_id("product-card")).to_have_count(8)
    expect(second.get_by_test_id("cart-badge")).to_be_hidden()        # the second customer's cart is empty
    for p in pages:
        p.context.close()


def test_admin_and_customer_together(admin_page, customer_page):
    """A customer cannot open the admin page; the admin can. Same browser, separate contexts."""
    customer_page.goto("/admin")
    expect(customer_page.get_by_test_id("forbidden")).to_be_visible()
    admin_page.goto("/admin")
    expect(admin_page.get_by_test_id("admin-product-row")).to_have_count(12)
```

Expected: 6 passed.

</details>

### Part C: Measure (15 min)

Run the real-time framework's UI tests and look at `--durations=10`. Then change `customer_page` there to log in through the form instead of the cookie, and run again. How much slower is it?

## 7. Assignment (due before Day 28)

1. Write the logout security test: save a customer's storage state, log out in the UI, then start a new context from the saved state and open /cart. What should happen, and what does ShopEasy do?
2. Save a second role state for a customer and write a test where the admin adds a product and the customer finds it in a search.
3. Explain in five lines why per-test customers make parallel runs safe.

## 8. Quiz

<details><summary>1. What is the difference between a context and a page?</summary>

A context is an isolated browser profile with its own cookies and storage; a page is one tab inside a context.

</details>

<details><summary>2. Why is a new context per test fast?</summary>

It reuses the already running browser; creating a context takes milliseconds, unlike starting a browser.

</details>

<details><summary>3. What does `context.storage_state(path=...)` save?</summary>

The context's cookies and local storage, as a JSON file that a new context can start from.

</details>

<details><summary>4. Why must auth files never be committed?</summary>

They hold live session data: anyone with the file can act as that user until the session expires.

</details>

<details><summary>5. How do you change the context options for one test only?</summary>

With the `@pytest.mark.browser_context_args(...)` marker, or by creating the context yourself with `browser.new_context(...)`.

</details>

<details><summary>6. How do you start a test logged in without the login form?</summary>

Log in through the API, then add the session cookie to the browser context (`context.add_cookies([...])`), or create the context from a saved storage state.

</details>

<details><summary>7. Why wait for the header's user name after logging in, instead of the URL?</summary>

The products page changes its URL a moment later (it adds the search to the address), so a URL pattern matched only sometimes and the wait was flaky. The user name is what the user sees and does not change.

</details>

## 9. Interview questions with model answers

<details><summary>1. How do you avoid logging in through the UI in every test?</summary>

A session fixture logs in once (through the UI or, faster, the login API) and saves the storage state, or each test gets a fresh user through the API and the browser gets the session cookie. Login itself is still tested by a few tests with a clean context. One state per role, created each run and never committed.

</details>

<details><summary>2. How would you test a feature with two users interacting?</summary>

Two browser contexts in one test, each with its own login, acting as separate people in the same browser: for example the admin ships an order in one context and the customer sees "Shipped" in the other.

</details>

<details><summary>3. What security checks do you do around login?</summary>

Wrong and unknown credentials give the same message; lockout after repeated failures; protected pages redirect to login; customers cannot reach admin pages or other customers' data; logout ends the session on the server so an old cookie stops working; session files are never committed.

</details>

## 10. Recap

1. Browser, context, page: each test gets its own context; several contexts are several users.
2. Log in through the UI once and save the storage state, or through the API with a session cookie.
3. A new user per test keeps tests independent and parallel-safe.
4. Test roles and access control with one context per role.
5. Login files are live keys: temporary, per run, never committed.
