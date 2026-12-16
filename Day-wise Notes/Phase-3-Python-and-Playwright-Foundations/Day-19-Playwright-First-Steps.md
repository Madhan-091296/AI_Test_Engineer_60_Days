# Day 19: Playwright First Steps

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you meet **Playwright**, the tool you will use for UI, API, visual and mobile testing for the rest of the course. You learn how it controls a browser, install it, and write scripts that open ShopEasy, log in, search, add a product to the cart and check the results. Everything is plain Python scripts today; Day 23 turns them into a Pytest suite.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | How Playwright works, what it gives you, setup, browser and page, first locators, actions, reading values, checking results with `expect`, screenshots |
| Hands-on lab | 100 min | Five scripts on ShopEasy: first look, valid login, invalid logins, search and add to cart, the cart page |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain how Playwright controls a browser, and what browser, context and page are.
2. Install Playwright and its browsers, and run a script headed and headless.
3. Navigate, find elements with user-facing locators, and act on them.
4. Read text and values from the page.
5. Check results with `expect`, and take screenshots as evidence.

**Before you start.** Day 18 done. ShopEasy running at http://127.0.0.1:8000 (Day 18, section 2).

## At work: where today's skill is used

> 🏢 **At work.** A food-delivery company runs the same 50 checks on its ordering website before every release: two people, one full day. Automated with Playwright, the same checks run in four minutes, every night, in three browsers, and the testers spend their day on the new features instead. Today you write the first of those checks.

## 1. How Playwright works

![Playwright architecture](../images/d19-playwright-architecture.svg)

> 💡 **In plain words:** Playwright is a remote control for the browser. Your script presses the buttons on the remote; a small helper program (the receiver) makes the browser do it, and reports back what happened.

```
Your Python test  →  Playwright library  →  Playwright driver (installed with the library)  →  browser
```

- **Playwright library:** the Python package you call (`page.get_by_role(...).click()`).
- **Playwright driver:** a helper program installed with the package. It keeps one fast connection open to the browser and speaks each browser's own debugging protocol, so commands and events (page loaded, request sent, pop-up opened) flow both ways.
- **Browsers:** `playwright install` downloads Chromium, Firefox and WebKit (the engine behind Safari) builds that match your Playwright version. You can also drive the Google Chrome or Microsoft Edge already on your computer.

Two ideas you will meet in every test:

| Object | What it is |
| --- | --- |
| `browser` | One running browser (for example Chromium) |
| `context` | A fresh, private profile inside that browser: its own cookies and storage, like an incognito window. Opening one takes milliseconds |
| `page` | One tab in a context |

Each test gets a new context, so tests never share cookies or logins. Day 27 uses contexts for two users at once and for saved logins.

## 2. What Playwright gives you

![What Playwright gives you](../images/d25-playwright-features.svg)

| Feature | What it means for a tester | Day |
| --- | --- | --- |
| Auto-waiting | Every action waits until the element is ready: no sleeps, far fewer flaky tests | 21 |
| Web-first assertions | `expect()` keeps checking until the page is right or the timeout passes | 21 |
| Three browser engines | Chromium, Firefox and WebKit (Safari's engine), plus installed Chrome and Edge | 23 |
| Fast isolation | A new browser context per test in milliseconds: no shared cookies or logins | 23, 27 |
| Codegen | Records your clicks as code and suggests good locators | 25 |
| Trace viewer and Inspector | Replay any run step by step; step through a test and try locators | 26 |
| Emulation | Phones, tablets, location, language, time zone, dark mode, offline, the clock | 28, 38 |
| Network control | Block, mock, change and record the page's requests | 29 |
| API testing | Send API requests directly with `APIRequestContext`, in the same tests | 34-36 |
| Screenshots and video | Evidence of failures, and visual regression tests | 23, 37 |
| Languages | Python (this course), TypeScript/JavaScript, Java and C#, with the same concepts | - |

## 3. Setup

```bash
mkdir day19 && cd day19
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install pytest-playwright      # the Playwright library plus its Pytest plugin (Day 23)
playwright install                 # downloads Chromium, Firefox and WebKit (a few hundred MB, once)
```

If `playwright` is not found, use `python -m playwright install`. On Linux CI machines add `--with-deps` to install system libraries too.

## 4. Your first script

`first_look.py`:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:                       # start Playwright; it stops at the end of the block
    browser = p.chromium.launch(headless=False, slow_mo=500)   # show the window, slow it down
    page = browser.new_page()                      # a new context with one tab
    page.goto("http://127.0.0.1:8000/products")
    print("Title:", page.title())                  # Products | ShopEasy
    print("URL:  ", page.url)
    page.screenshot(path="products.png", full_page=True)
    browser.close()
```

```bash
python first_look.py
```

| Option | Meaning |
| --- | --- |
| `headless=False` | Show the browser window. The default, `True`, runs without a window: faster, used in CI |
| `slow_mo=500` | Wait 500 ms between actions, so you can watch |
| `p.firefox.launch()`, `p.webkit.launch()` | Other engines, same code |
| `p.chromium.launch(channel="chrome")` | The Google Chrome installed on your computer |

We use Playwright's **sync** API: each line finishes before the next starts. There is also an async API for advanced programs; tests do not need it.

## 5. Browser and page commands

```python
page.goto("http://127.0.0.1:8000/login")   # open a URL; waits for the page to load
page.title()                                # "Log in | ShopEasy"
page.url                                    # current URL (a property: no brackets)
page.go_back(); page.go_forward(); page.reload()
page.set_viewport_size({"width": 375, "height": 812})   # phone-sized window
page.screenshot(path="page.png", full_page=True)
page.content()                              # the current HTML of the DOM
context = page.context                      # the context the page belongs to
second_tab = context.new_page()             # another tab, same cookies
page.close(); browser.close()
```

## 6. Finding elements: first locators

> 💡 **In plain words:** a Playwright locator is a saved search, not a found element. Like a sticky note saying "the Log in button": every time you use it, Playwright looks again, so it always finds the button that is there *now*.

The locators you need today (Day 20 covers all of them in depth):

```python
page.get_by_role("button", name="Log in")       # by role and accessible name (preferred)
page.get_by_label("Email")                       # a form field by its label
page.get_by_placeholder("Search by name")        # a field by its placeholder
page.get_by_text("Your cart is empty.")          # by visible text
page.get_by_test_id("cart-badge")                # by data-testid="cart-badge"
page.locator("#email")                           # CSS
page.locator("//h1")                             # XPath (starts with //)
```

Narrow down to one card, then search inside it:

```python
card = page.get_by_test_id("product-card").filter(has_text="Wireless Mouse")
card.get_by_role("button", name="Add to cart").click()
```

**Strict mode:** an action needs a locator that matches exactly one element. If it matches more, Playwright stops with "strict mode violation" instead of guessing. You will meet this often; Day 20 shows how to fix it.

## 7. Actions

```python
page.get_by_label("Email").fill("asha@shopeasy.test")       # clears the box, then types
page.get_by_label("Password").fill("Passw0rd!")
page.get_by_role("button", name="Log in").click()
page.get_by_label("Search products").press_sequentially("mou", delay=100)  # key by key
page.keyboard.press("Enter")
page.get_by_label("Sort by").select_option(label="Price (low to high)")
page.get_by_label("Express").check()                         # radio buttons and checkboxes
page.get_by_text("Wireless Mouse").hover()
page.get_by_label("Email").clear()
```

Before every action Playwright waits until the element is visible, enabled and not covered: no `sleep` needed (Day 21 explains the details).

## 8. Reading values

Each of these reads the page **once**, right now:

```python
page.get_by_role("heading", level=1).inner_text()                  # "Products"
page.get_by_test_id("product-name").all_inner_texts()               # every product name: a list
page.get_by_test_id("product-card").count()                         # how many cards
page.get_by_label("Email").input_value()                            # what is typed in a box
page.get_by_role("link", name="Terms and conditions").get_attribute("href")   # "/terms"
page.get_by_test_id("cart-badge").is_visible()                       # True or False
```

## 9. Checking results with `expect`

A script that does not check anything is not a test. `expect` is Playwright's assertion:

```python
import re
from playwright.sync_api import expect

expect(page).to_have_url(re.compile(r"/products"))
expect(page).to_have_title("Products | ShopEasy")
expect(page.get_by_test_id("user-name")).to_have_text("Hi, Asha")
expect(page.get_by_test_id("cart-badge")).to_have_text("1")
expect(page.get_by_test_id("login-error")).to_be_visible()
expect(page.get_by_test_id("product-card")).to_have_count(8)
```

If the check is not true, `expect` **keeps checking** for up to 5 seconds (the page may still be loading), then stops with an `AssertionError` showing what it expected and what it found. For plain Python values you collected yourself, use `assert`:

```python
names = page.get_by_test_id("product-name").all_inner_texts()
assert names == sorted(names), names
```

> ⚠️ **Common mistake:** `assert page.get_by_test_id("cart-badge").inner_text() == "1"` reads once, immediately, and fails if the badge updates a moment later. Use `expect(...).to_have_text("1")` for anything on the page.

## 10. Hands-on lab (100 min)

ShopEasy must be running. Start each script with:

```python
import re
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8000"
```

### Script 1: First look (10 min)

Run `first_look.py` (section 4) in Chromium, then change one line to run it in Firefox and in WebKit. Open the three screenshots: do they look the same?

### Script 2: Valid login (20 min)

```python
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=300)
    page = browser.new_page()
    page.goto(f"{BASE}/login")
    page.get_by_label("Email").fill("asha@shopeasy.test")
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()

    expect(page).to_have_url(re.compile(r"/products"))
    expect(page.get_by_test_id("user-name")).to_have_text("Hi, Asha")
    print("PASS: valid login")
    browser.close()
```

Then change the expected text to "Hi, Ravi" and run it again: read the failure message. What did `expect` wait for, and what did it find?

### Script 3: Invalid logins (20 min)

Loop over three cases and check the message each time (a loop over a list of dictionaries, from Day 16):

```python
cases = [
    {"email": "asha@shopeasy.test", "password": "wrong", "message": "Email or password is incorrect."},
    {"email": "nobody@shopeasy.test", "password": "Passw0rd!", "message": "Email or password is incorrect."},
    {"email": "locked@shopeasy.test", "password": "Passw0rd!", "message": "Your account is locked. Contact support."},
]
```

For each: open /login, fill, click, `expect(page.get_by_test_id("login-error")).to_have_text(case["message"])`, and print PASS with the case.

> ⚠️ Five wrong passwords lock an account (that is a ShopEasy rule). If Asha gets locked while you practise, restart the app with `python -m shopeasy_app --reset`.

### Script 4: Search and add to cart (25 min)

After logging in as Asha:

1. Search for "mouse" and check that exactly one card is shown and the result line says "1 product".
2. Add "Wireless Mouse" to the cart (scope the button to its card, section 6).
3. Check the toast says "Wireless Mouse added to your cart" and the badge says "1".
4. Search for "book": no product name contains it, so check the empty-state message. Then clear the search box, choose the category Books, and check there are 3 cards.

### Script 5: The cart page (25 min)

1. Open /cart and check the row for Wireless Mouse is there.
2. Read the total with `inner_text()` and convert it to a number (Day 15: `"Rs 799.00"` → `799.0`).
3. Choose Express delivery and check the delivery line says "Rs 149.00".
4. Take a full-page screenshot as evidence, named with the current date and time.

The [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md) does all of this with page objects and Pytest; you will build the same structure by Day 24. The [Phase 3 demo](../../Phase-wise%20Demos/Phase-3-Playwright-Pytest-Framework/README.md) has the same kind of scripts for the public Sauce Demo site, for extra practice.

## 11. Assignment (due before Day 20)

1. Write `checkout_script.py`: log in as Ravi, add Clean Code, open the cart, go to checkout, fill the address (use Day 18's form locators), pay with UPI `ravi@okbank`, place the order, and check the confirmation message. Print the order number.
2. Run Script 2 headless in all three browsers and time each run (`time.perf_counter()`).
3. Ask AI to write Script 4 for you. Run it, and list everything you had to fix.

## 12. Quiz

<details><summary>1. What is the difference between a browser, a context and a page?</summary>

A browser is one running browser; a context is a private profile inside it with its own cookies; a page is one tab in a context.

</details>

<details><summary>2. What does `playwright install` do?</summary>

Downloads the Chromium, Firefox and WebKit builds that match your Playwright version.

</details>

<details><summary>3. What do `headless=False` and `slow_mo=500` do?</summary>

Show the browser window, and wait 500 ms between actions so you can watch.

</details>

<details><summary>4. Why is a locator called a "saved search"?</summary>

Creating it does not find anything. Playwright searches the page each time the locator is used, so it always finds the current element.

</details>

<details><summary>5. A locator matches three elements and you call `.click()`. What happens?</summary>

Playwright stops with a strict mode violation. Make the locator unique (for example scope it to one card) or choose one on purpose.

</details>

<details><summary>6. What is the difference between `inner_text()` and `input_value()`?</summary>

`inner_text()` reads an element's visible text; `input_value()` reads what is typed in an input, textarea or select.

</details>

<details><summary>7. Why use `expect(locator).to_have_text("1")` instead of `assert locator.inner_text() == "1"`?</summary>

`expect` keeps checking until the text matches or the timeout passes; `inner_text()` reads once and fails if the page is still updating.

</details>

<details><summary>8. What do you get from `page.url` and from `page.title()`?</summary>

The current address, and the text of the page's `<title>`.

</details>

## 13. Interview questions with model answers

<details><summary>1. How does Playwright work under the hood?</summary>

The test calls the Playwright library, which sends commands to the Playwright driver process. The driver keeps a connection open to the browser and uses each engine's own debugging protocol, so it receives events too (requests, dialogs, new pages). Browsers are downloaded by `playwright install` in versions matched to the library. Each test runs in a new browser context, an isolated profile that is very fast to create.

</details>

<details><summary>2. Why do teams choose Playwright for web test automation?</summary>

Auto-waiting and retrying assertions remove most timing flakiness; a fresh browser context per test keeps tests isolated and fast; one tool covers Chromium, Firefox and WebKit, network mocking, API testing, device emulation and visual checks; and codegen, the Inspector and the trace viewer make tests quick to write and failures quick to explain.

</details>

<details><summary>3. What browsers can Playwright test?</summary>

Chromium, Firefox and WebKit engines, plus branded Google Chrome and Microsoft Edge through channels. WebKit lets you test Safari's engine on Windows and Linux.

</details>

## 14. Recap

1. Playwright drives Chromium, Firefox and WebKit through its driver; each test gets a fresh context.
2. `sync_playwright()` → `launch()` → `new_page()` → `goto()` is the start of every script.
3. Find elements the way users see them: role and name, label, text, test id.
4. Act with `fill`, `click`, `check`, `select_option`; read with `inner_text`, `input_value`, `count`.
5. Check with `expect` for the page, `assert` for plain values; screenshots are evidence.
