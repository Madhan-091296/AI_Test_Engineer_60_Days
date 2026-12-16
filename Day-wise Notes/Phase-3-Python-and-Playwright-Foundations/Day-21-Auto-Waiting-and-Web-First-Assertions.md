# Day 21: Auto-Waiting and Web-First Assertions

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Timing is the number one cause of flaky tests: the test acts or checks before the page is ready. Playwright solves most of it for you, if you let it. Today you learn exactly what Playwright waits for before every action, how `expect` keeps checking, how to set timeouts, the few cases where you wait on purpose, and what never to do. You prove each idea with six experiments on ShopEasy, including a deliberately slow server.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Why waiting matters, actionability checks, web-first assertions, timeouts, waiting on purpose, anti-patterns |
| Hands-on lab | 100 min | Six timing experiments on ShopEasy; extra practice on dynamic pages |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain why tests that pass on your laptop fail on a slower machine.
2. List the actionability checks Playwright runs before an action.
3. Use web-first assertions for every check on the page, with custom messages.
4. Set timeouts globally and for one step, and know when each is right.
5. Wait on purpose for a URL, a response or a condition, and never with fixed sleeps.

**Before you start.** Day 20 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A bank's internet-banking tests pass on a tester's laptop but fail on the build server every few runs. The server is slower, and an old test clicked "Transfer" before the button was enabled. Someone "fixed" it with `sleep(5)`; the suite became 20 minutes slower and still failed on busy days. Replacing every sleep with the right wait made it faster *and* stable.

## 1. Why waiting matters

![Sleep vs auto-waiting](../images/d20-sleep-vs-wait.svg)

> 💡 **In plain words:** a web page loads like food arriving at a restaurant table: not all at once. Clicking too early is like trying to eat before the plate arrives.

Your script runs faster than the page. If it acts before JavaScript has added or enabled an element, the action fails or does nothing, even though the element would be ready a moment later. The test is then **flaky**: it passes sometimes and fails sometimes.

**Never use `time.sleep(5)` or `page.wait_for_timeout(5000)` as a fix.** A fixed pause wastes time when the page is fast and still fails when the page is slower than the pause. Wait for a **condition** instead; in Playwright, that is usually automatic.

## 2. Auto-waiting: the actionability checks

![Actionability checks](../images/d20-actionability.svg)

> 💡 **In plain words:** auto-waiting is a polite assistant who, when you say "click Pay", waits until the button is on screen, still, enabled and not covered by a pop-up, and only then clicks.

Before every action, Playwright waits until the element passes the checks the action needs, up to the action timeout:

| Check | Meaning | Needed by |
| --- | --- | --- |
| Attached | The element is in the DOM | every action |
| Visible | It has a size and is not hidden | click, fill, check, hover |
| Stable | It is not moving (animation finished) | click, check, hover |
| Receives events | Nothing else covers it (no overlay or spinner on top) | click, check, hover |
| Enabled | Not `disabled` | click, fill, check, select |
| Editable | Enabled and not read-only | fill, clear |

If the checks do not pass in time, the action fails with a `TimeoutError` that explains what it was waiting for, for example `element is not enabled` or `<div class="overlay"> intercepts pointer events`. That message is your first debugging clue (Day 26).

Avoid `click(force=True)`: it skips the checks and clicks anyway, so the test can pass while a real user could not click.

## 3. Web-first assertions

> 💡 **In plain words:** a web-first assertion keeps checking for a few seconds, like watching a kettle until it boils, instead of looking once and declaring "it's not boiling".

`expect` retries until the condition is true or the timeout (5 seconds by default) passes:

```python
import re
from playwright.sync_api import expect

# the page
expect(page).to_have_url(re.compile(r"/products"))
expect(page).to_have_title("Products | ShopEasy")

# state
expect(locator).to_be_visible();   expect(locator).to_be_hidden()
expect(locator).to_be_enabled();   expect(locator).to_be_disabled()
expect(locator).to_be_checked();   expect(locator).to_be_editable()
expect(locator).to_be_focused();   expect(locator).to_be_empty()
expect(locator).to_be_attached();  expect(locator).to_be_in_viewport()

# content
expect(locator).to_have_text("Products")                # whole text (spaces trimmed)
expect(total).to_have_text(re.compile(r"^Rs [\d,]+\.\d{2}$"))
expect(error).to_contain_text("locked")                # part of the text
expect(names).to_have_text(["Ceramic Coffee Mug", "Clean Code"])  # every match, in order
expect(cards).to_have_count(8)
expect(email_box).to_have_value("asha@shopeasy.test")
expect(cart_link).to_have_attribute("href", "/cart")
expect(message).to_have_class(re.compile(r"\berror\b"))
expect(message).to_have_css("color", "rgb(179, 38, 30)")

# the opposite of any assertion
expect(badge).not_to_be_visible()
expect(locator, "error message must show after a failed login").to_be_visible()   # custom message
```

**Rule:** for anything on the page, use `expect`. A plain `assert locator.inner_text() == "Products"` reads once, immediately, and fails if the page is still updating. Use `assert` only for plain Python values you have already collected, such as a list of prices you want to check is sorted.

### Assertions that are not about one element

```python
expect(page).to_have_url(re.compile(r"/orders/SE-\d+"))
expect(page).to_have_title(re.compile("Order SE-"))
expect(page.get_by_test_id("product-card")).not_to_have_count(0)      # "at least one"
```

### `expect` versus `assert`: a quick rule

| You are checking... | Use |
| --- | --- |
| Anything on the page (text, visibility, count, value, URL) | `expect(...)`: it waits and retries |
| A Python value you already collected (a sorted list, a parsed total) | `assert`: there is nothing to wait for |

Collect values **after** an `expect` has proved the page is ready:

```python
expect(page.get_by_test_id("product-card")).to_have_count(8)     # 1. wait until the list is drawn
prices = page.get_by_test_id("product-price").all_inner_texts()  # 2. now read it once
assert prices == sorted(prices, key=lambda t: float(t[3:].replace(",", "")))   # 3. plain Python check
```

## 4. Timeouts

| Timeout | Default | Change it |
| --- | --- | --- |
| `expect` assertions | 5 s | `expect.set_options(timeout=10_000)` once, or `to_have_text("x", timeout=10_000)` per call |
| Actions (click, fill...) | 30 s | `page.set_default_timeout(10_000)`, or `click(timeout=5_000)` per call |
| Navigation (`goto`, `reload`) | 30 s | `page.set_default_navigation_timeout(60_000)` |

Raise a timeout only when the application is genuinely slow (a report that takes 20 seconds to generate), and only for that step. A larger global timeout makes every failing test slower to fail.

## 5. When you still wait on purpose

Auto-waiting covers actions and assertions. A few situations need an explicit wait for a **condition**:

```python
page.wait_for_url(re.compile(r"/orders/SE-\d+"))      # navigation after a click
page.wait_for_load_state("domcontentloaded")           # rarely needed: goto() already waits for "load"
page.locator(".spinner").wait_for(state="hidden")      # or: expect(spinner).to_be_hidden()
page.locator("#report").wait_for(state="visible", timeout=60_000)

with page.expect_response("**/api/orders") as info:    # wait for a network response (Day 29)
    page.get_by_role("button", name="Place order").click()
assert info.value.status == 201

page.wait_for_function("() => window.dataLoaded === true")   # a custom JavaScript condition
```

Avoid `wait_for_load_state("networkidle")` (waiting until there is no network traffic): modern pages that poll or stream never become idle, and the test gets slow or stuck. Wait for the element or response you need instead.

## 6. Never do this

| Anti-pattern | Why it hurts | Instead |
| --- | --- | --- |
| `time.sleep(3)`, `page.wait_for_timeout(3000)` | Always slow, still flaky | `expect(...)` or a wait for a condition |
| `time.sleep()` inside a route handler or event callback | Freezes Playwright's own event handling | `page.wait_for_timeout()` inside handlers (only to simulate slowness) |
| `click(force=True)` | Clicks what a user could not | Find out what blocks the click |
| `wait_for_load_state("networkidle")` | Never finishes on pages that poll | Wait for the element or response you need |
| `assert locator.inner_text() == ...` | Reads once | `expect(locator).to_have_text(...)` |
| A huge global timeout (60 s) | Every failure takes a minute to report | Normal timeouts; longer only for the slow step |
| Retrying the whole test until it passes | Hides real timing bugs | Fix the wait |

## 7. Hands-on lab: six timing experiments (100 min)

Run each experiment, predict the output **before** you run it, and write down why it behaves that way. Start ShopEasy fresh: `python -m shopeasy_app --reset`.

| # | Experiment | What it shows |
| --- | --- | --- |
| 1 | Count product cards right after `goto`, then after an `expect` | `count()` reads now; the list is drawn after an API call |
| 2 | Make the product API take 2 seconds, then 7 seconds | The default 5-second `expect` timeout; a longer timeout for one step only |
| 3 | Click the disabled Add to cart button of the out-of-stock charger | Actionability: Playwright waits for "enabled", then times out with a clear message |
| 4 | Add to cart and follow the toast message | Elements that appear and then disappear |
| 5 | Wait for the `POST /api/cart/items` response | Waiting for the network, and reading what the server answered |
| 6 | Place an order and wait for the order page | Waiting for navigation to a URL pattern |

Experiment 2 slows the server down with a **route handler** (Day 29 explains routes in full): every product request waits before it is sent on.

<details><summary>Answer: the complete experiment script</summary>

```python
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
```

Output on a fresh ShopEasy:

```
1. count() right after goto: 0
   after expect: 8
2. 2-second API: passed with the default 5-second timeout
   7-second API: failed after the default 5 seconds
   7-second API: passed with timeout=10_000 on that one assertion
3. click on a disabled button: Locator.click: Timeout 2000ms exceeded.
4. toast appeared, then disappeared; badge = 1
5. POST /api/cart/items -> 201 quantity now 2
6. order placed: SE-10001
```

Two mistakes were made while writing this script, and both are lessons. First, the slow-server handler used `time.sleep()`: that froze Playwright's own event handling and the timings made no sense; `page.wait_for_timeout()` inside the handler fixed it. Second, experiment 6 first timed out because the UPI ID was empty and the order was refused: when a wait times out, look at the page (a trace or a screenshot) before raising the timeout.

</details>

### Extra practice: dynamic pages

On https://the-internet.herokuapp.com: `/dynamic_loading/2` ("Hello World!" appears after about 5 seconds: check it with `expect` and with a one-time read, and compare); `/dynamic_controls` (the text box becomes enabled: check `to_be_disabled`, click Enable, check `to_be_enabled`, then type).

## 8. Assignment (due before Day 22)

1. Rewrite your Day 19 scripts so every check on the page is an `expect`; remove any `sleep`.
2. Start ShopEasy with a slow product list: `SHOPEASY_LATENCY_MS=4000 python -m shopeasy_app` (PowerShell: `$env:SHOPEASY_LATENCY_MS="4000"; python -m shopeasy_app`). Which of your scripts fail? Fix them without raising the global timeout.
3. Ask AI to "add waits" to a Playwright script. Did it add `wait_for_timeout`, `networkidle` or `force=True`? Replace each with the right condition.

## 9. Quiz

<details><summary>1. Why is `time.sleep()` (or `wait_for_timeout`) a bad way to wait?</summary>

It always waits the full time (slow) and still fails if the page takes longer (flaky). Wait for a condition instead.

</details>

<details><summary>2. Name four actionability checks Playwright runs before a click.</summary>

Attached, visible, stable, receives events (not covered), enabled.

</details>

<details><summary>3. How long does `expect` retry by default, and how do you change it for one assertion?</summary>

5 seconds. Pass `timeout=` to that assertion, for example `to_have_count(8, timeout=10_000)`.

</details>

<details><summary>4. Why did experiment 1 count 0 cards?</summary>

`count()` reads the page immediately, and ShopEasy draws the cards after its product API answers.

</details>

<details><summary>5. What happens when you click a disabled button?</summary>

Playwright waits for it to become enabled until the action timeout, then fails with a message saying it was waiting for the element to be enabled.

</details>

<details><summary>6. How do you check something that appears and then disappears, such as a toast?</summary>

`expect(toast).to_have_text(...)` (or `to_be_visible()`) while it is there, then `expect(toast).to_be_hidden()`.

</details>

<details><summary>7. Why start `expect_response` before the click?</summary>

The response can arrive during the click; a listener started afterwards may miss it.

</details>

<details><summary>8. Why avoid `wait_for_load_state("networkidle")`?</summary>

Pages that keep polling or streaming never become idle, so the wait is slow or times out. Wait for the specific element or response instead.

</details>

## 10. Interview questions with model answers

<details><summary>1. How does Playwright handle waits?</summary>

Actions auto-wait for actionability checks (attached, visible, stable, receiving events, enabled, editable) and `expect` assertions retry until a timeout. Explicit waits are only needed for special cases: a URL change, a network response, a custom JavaScript condition, or an element that must disappear. I never use fixed sleeps.

</details>

<details><summary>2. A test passes locally and fails in CI with a timeout. What do you do?</summary>

Open the CI trace or screenshot to see what the page showed when it timed out: often an error, an empty form field or a slower API, not a slow element. Fix the cause or the wait; raise a timeout only for a step that is genuinely slow, never globally.

</details>

<details><summary>3. What is the difference between an action timeout and an assertion timeout?</summary>

The action timeout limits how long an action waits for actionability (30 s by default in the library); the assertion timeout limits how long `expect` keeps retrying (5 s by default). Both can be set globally or per call.

</details>

## 11. Recap

1. Pages load late: wait for conditions, never for a fixed time.
2. Actions auto-wait for actionability; `expect` retries until true.
3. `count()`, `inner_text()` and friends read now: wait with `expect` first.
4. Raise a timeout only for the step that is slow.
5. Wait on purpose only for URLs, responses, custom conditions or things that must disappear.
