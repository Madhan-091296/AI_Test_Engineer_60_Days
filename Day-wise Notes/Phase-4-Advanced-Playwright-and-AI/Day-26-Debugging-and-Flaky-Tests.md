# Day 26: Debugging and Flaky Tests with the Trace Viewer and AI

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

A red test is only useful if you can say quickly *why* it is red. Today you learn to triage failures, read Playwright's error messages and call logs, and use Playwright's debugging tools: the Inspector, the trace viewer, videos, screenshots and the browser's own error messages. Then you hunt down flaky tests at the root, and use AI as a debugging partner with real evidence.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Failure triage, reading errors and call logs, common Playwright errors, Inspector, trace viewer, video, console and page errors, flaky causes and fixes, AI-assisted debugging |
| Hands-on lab | 85 min | Fix 5 intentionally broken tests using the trace viewer and Inspector, prove the fixes, catch a hidden JavaScript error |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Classify a failure as product bug, test bug, environment problem or flaky test.
2. Read a Playwright error and its call log, and know the usual cause of each common error.
3. Debug with the Inspector (`PWDEBUG=1`, `page.pause()`) and the trace viewer.
4. Catch JavaScript errors the user never sees, and find and fix the root cause of flaky tests.
5. Debug with AI by giving it real evidence, and prove a fix with repeated runs.

**Before you start.** Day 25 done. The [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md) installed; `pip install pytest-repeat`.

## At work: where today's skill is used

> 🏢 **At work.** A hotel-booking site's overnight run shows 12 red tests. Are they real bugs, broken tests, or a slow test server? Developers will not look until you tell them which. With a Playwright trace for each failure, a tester answers in minutes: 9 test bugs from a renamed button, 2 timeouts from a slow server, and 1 real bug, with the exact network call that returned an error.

## 1. Failure triage

![Failure triage](../images/d24-triage.svg)

When a test fails, ask in this order:

1. **Does it fail when I run it alone, locally?** If not, suspect order dependence or shared data.
2. **Does the feature work when I do it by hand?** If not, it is probably a **product bug**: report it.
3. **Did the UI change** (locator, text, flow)? Then it is a **test bug**: update the test or page object.
4. **Is the environment healthy** (site up, test data present, correct build)? If not, it is an **environment problem**.
5. **Does it pass and fail randomly** with no code change? It is **flaky**: find the cause, do not just re-run.

## 2. Reading a Playwright failure

> 💡 **In plain words:** an error message with a call log is a flight's black box: it records what Playwright was trying to do, what it saw, and why it gave up. Read it before you touch the code.

A failed action (from today's broken tests on ShopEasy):

```
broken_examples\test_broken.py:14: in test_1_log_in
E   playwright._impl._errors.TimeoutError: Locator.fill: Timeout 3000ms exceeded.
E   Call log:
E     - waiting for get_by_label("E-mail")
```

Reading: `fill` waited 3 seconds for a box labelled "E-mail" and never found one. The label is wrong, or the page is not the one you think. Pick locator on the login page answers which (the label is "Email").

A failed assertion:

```
broken_examples\test_broken.py:28: in test_3_first10_discount_on_headphones
E   AssertionError: Locator expected to have text '- Rs 799.90'
E   Actual value: - Rs 200.00
E   Call log:
E     - Expect "to_have_text" get_by_test_id("summary-discount") with timeout 3000ms
E     - waiting for get_by_test_id("summary-discount")
E       - locator resolved to <dd data-testid="summary-discount">Rs 0.00</dd>
E       - unexpected value "Rs 0.00"
E       9 × locator resolved to <dd data-testid="summary-discount">- Rs 200.00</dd>
E         - unexpected value "- Rs 200.00"
```

Reading: at first the discount was Rs 0.00 (the coupon was still being applied), then it showed `- Rs 200.00` nine times in a row. This is not timing: the page settled on a value. Either the product is wrong or the test expects the wrong value. Check the requirement: FIRST10 is 10%, **at most Rs 200** ([REQ-CART-03](../../Real-Time-Project/docs/requirements.md)). The test is wrong.

How to read any failure:

1. The **first line** after `E`: the error type and what was being done.
2. The **call log**: what Playwright waited for and what it found each time.
3. The **file and line** at the top: the deepest line in your own code.
4. The **evidence**: screenshot, trace or video of that moment.

## 3. Common Playwright errors

| Error (key words) | Usual cause | What to do |
| --- | --- | --- |
| `TimeoutError ... waiting for locator(...)` | Wrong locator, element not on this page, or the previous step did not navigate | Check with Pick locator; look at the trace's DOM snapshot at that moment |
| `strict mode violation: ... resolved to 2 elements` | Locator not unique | Make it unique, or choose `.first` / `.nth()` on purpose |
| `element is not visible` / `not enabled` / `not editable` | Hidden or disabled element; maybe the wrong one of two similar ones | Wait for the state that enables it; check you have the right element |
| `<div ...> intercepts pointer events` | A banner, modal or spinner covers the element | Close or wait for the cover; ask whether a user is blocked too |
| `AssertionError: Locator expected ... Actual value` | Wrong result or outdated expectation | Compare with manual behaviour: product bug or test bug |
| `net::ERR_NAME_NOT_RESOLVED`, `ERR_CONNECTION_REFUSED` | Site down, wrong URL, no network or VPN | Environment problem: check the URL and the site |
| `Target page, context or browser has been closed` | The page was used after the test or fixture closed it | Do not keep pages in globals; check fixture scope |
| `Execution context was destroyed` | `evaluate` ran while the page was navigating | Wait for the navigation (`wait_for_url`) first |

## 4. Playwright's debugging tools

![Debugging tools](../images/d24-debug-tools.svg)

### Watch it: headed and slow

```bash
pytest tests/ui/test_checkout.py -k upi --headed --slowmo 500
```

### Step through it: the Inspector

```bash
PWDEBUG=1 pytest -k checkout          # PowerShell: $env:PWDEBUG="1"; pytest -k checkout
```

The browser opens with the **Playwright Inspector** and pauses before the first action. Step over each action and watch the element being highlighted, edit a locator and see what it matches, or resume. To pause at one exact place, add `page.pause()` to the test while debugging (and remove it afterwards). You can also set a breakpoint in VS Code and debug the test like any Python code.

### Replay it: the trace viewer

> 💡 **In plain words:** a trace is a CCTV recording of the test with a full copy of the page at every step, so you can rewind to the moment it failed and look around, even on a machine where it ran hours ago.

```bash
pytest --tracing retain-on-failure       # keep a trace for each failed test (already in the framework's pytest.ini)
playwright show-trace test-results/<test-folder>/trace.zip
```

Or drop the `trace.zip` on https://trace.playwright.dev (it opens in your browser; nothing is uploaded). The trace viewer shows:

| Tab | What you see |
| --- | --- |
| Actions | Every step with its duration; click one to jump to that moment |
| Before / After snapshots | The real DOM before and after the step: inspect elements, use Pick locator |
| Call log | What Playwright waited for, exactly as in the error |
| Console | Browser console messages and JavaScript errors |
| Network | Every request with status, timing, headers and body |
| Source | Your test code, with the current line highlighted |

Traces are the best evidence from CI: the run is gone, but the trace lets you look at the page as it was. Options: `on`, `off`, `retain-on-failure`. Keep `retain-on-failure` in CI so traces exist only for failures.

### Watch the replay: video

```bash
pytest --video retain-on-failure         # a .webm video for each failed test
```

### Listen to the browser: console and page errors

A page can look fine while its JavaScript is failing. Playwright can listen:

```python
page.on("console", lambda message: print(message.type, message.text))   # console.log, console.error...
page.on("pageerror", lambda error: print("JavaScript error:", error))    # uncaught exceptions
```

A fixture can collect uncaught errors so a test can assert there are none:

```python
@pytest.fixture
def page_errors(page) -> list[str]:
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    return errors


def test_no_javascript_errors_while_shopping(customer_page, page_errors):
    products = ProductsPage(customer_page).open().add_to_cart("Ceramic Coffee Mug")
    expect(products.header.cart_badge).to_have_text("1")
    assert page_errors == [], f"JavaScript errors: {page_errors}"
```

The real-time framework goes one step further: an `autouse` fixture in its `conftest.py` (`no_javascript_errors`) listens on **every** UI test and fails it if the page throws a JavaScript error, unless the test is marked `allow_js_errors`. A page that looks fine but throws errors is a bug a user meets later. Console *messages* are noisier (third-party scripts log errors too), so check them, but filter before failing a test on them.

## 5. Flaky tests

> 💡 **In plain words:** a flaky test is a smoke alarm that sometimes goes off for burnt toast: people start ignoring it, and then they ignore the real fire too. Fix or quarantine flaky tests quickly.

A **flaky test** passes and fails on the same code. Flaky tests destroy trust: teams start ignoring red builds. Playwright removes most timing flakiness, so what remains usually has a different cause:

| Cause | Example | Fix |
| --- | --- | --- |
| One-time reads | `assert locator.inner_text() == ...` while the page updates | `expect(locator).to_have_text(...)` |
| Fixed waits | `wait_for_timeout(2000)` that is sometimes too short | Wait for the condition |
| Shared or leftover data | Two tests edit the same booking | Each test creates and cleans its own data (Day 30) |
| Order dependence | Test B only passes after Test A | Every test gets a new context; make tests independent; run in random order to expose it |
| Animations and overlays | Assertion on an element that is still sliding in | Assert the end state; `animations="disabled"` for screenshots |
| Environment | Slow test server at peak time, third-party scripts | Stable environment; mock third parties (Day 29); timeouts for slow steps only |
| Time and data | "Today", sorting ties, random products | Fix the clock (Day 28), control the data |
| Window size and browser | Element hidden behind the mobile menu at small sizes | Fixed viewport in `browser_context_args` |
| Parallel runs | Two workers use the same user account | Separate test data per worker (Day 30) |

**Re-running failed tests automatically** (`pytest-rerunfailures`, `--reruns 2`) hides flakiness, and sometimes real intermittent bugs. Use it only as a short-term measure, and track which tests needed reruns.

Quarantine: move a known-flaky test into a separate marker (`@pytest.mark.quarantine`) so it does not block builds, with a ticket to fix it.

## 6. AI-assisted debugging

AI is good at matching a symptom with known causes. Give it evidence, not just "my test fails":

```
My Playwright (Python, sync API) + Pytest test fails intermittently (about 1 run in 5).
Classify the most likely cause (product bug, test bug, timing, data, order dependence,
overlay, environment) and suggest a fix that fits my framework (page objects, expect for
checks, no wait_for_timeout, no force=True).

Test code: <paste>
Page object method: <paste>
Full error with call log: <paste>
From the trace at the failing step: <the DOM snippet around the element, console errors,
the last network requests and their status codes>
What I already checked: works manually; fails more often with -n 4.
```

Screenshots from the trace or the failure screenshot can go to an AI with vision: "what on this screen could block a click on Checkout?"

Then verify: apply the fix and **run the test many times** to prove it is stable:

```bash
pytest tests/ui/test_checkout.py -k upi --count=20 -x       # pytest-repeat
pytest -n 4 --count=5                                          # also under parallel load
```

## 7. Hands-on lab: fix 5 broken tests (85 min)

Work in the real-time framework. The folder `broken_examples/` holds five tests that fail on purpose; they use the same fixtures as the real suite.

### Step 1: Triage without the code (15 min)

```bash
pytest broken_examples
```

For each failure, read only the error and call log. Write your guess: product bug, test bug, timing or order dependence, and why.

### Step 2: Investigate with tools (40 min)

For each test, use at least one tool and note which one gave the answer:

- **Test 1:** Pick locator in the Inspector (`PWDEBUG=1 pytest broken_examples -k log_in`).
- **Test 2:** Run it headed with `--slowmo 500`. When do the cards appear compared with the `count()`?
- **Test 3:** Read the call log, then [requirements.md](../../Real-Time-Project/docs/requirements.md). Product or test?
- **Test 4:** Run `test_4b` alone, then with `test_4a`. Does order help? Why can it never pass?
- **Test 5:** Read the strict mode error: which two elements matched, and which one did the test mean?

Open the trace of one failure: `playwright show-trace test-results/<folder>/trace.zip`. Step to the failing action and look at the DOM snapshot, the console and the network tabs.

### Step 3: Fix and prove (20 min)

Fix each test in the right way and prove each fix with `--count=10` (pytest-repeat).

<details><summary>Answers</summary>

1. Test bug: the label is "Email", not "E-mail" (`get_by_label("Email")`).
2. Timing: `count()` reads once, before the product API answers; use `expect(cards).to_have_count(8)`.
3. Test bug: FIRST10 is capped at Rs 200, so the expected text is `- Rs 200.00`.
4. Order dependence: every test gets a new customer and a new browser context; `test_4b`'s customer has an empty cart. A test must create what it needs (`customer.api.cart.add(...)`).
5. Test bug: `get_by_label("UPI")` matches the radio button and the "UPI ID" box; use `get_by_role("radio", name="UPI")`.

</details>

### Step 4: Product bugs (10 min)

Now the bugs are in the product, not the tests:

```bash
pytest --bugs-mode -n 4 -m "smoke or ui" -q
```

ShopEasy starts with seven deliberate bugs. Pick two failures, open their traces, and write a bug report for each with the [template](../../Real-Time-Project/docs/bug-reports.md). The answer key is in [bugs-mode.md](../../Real-Time-Project/docs/bugs-mode.md).

## 8. Assignment (due before Day 27)

1. Run your whole Day 25 suite 10 times (`--count=10`) and in random order (`pip install pytest-randomly`). Report any flaky test, its cause and your fix.
2. Add a `page_errors` fixture to your Day 24 framework (or make it `autouse`, as the real-time framework does) and use it in your three most important journeys.
3. Write a one-page "failure triage guide" for your team based on sections 1 to 4, including how to open a trace from CI.
4. Collect one real failure from your suite and the AI conversation that helped (or failed to help) fix it.

## 9. Quiz

<details><summary>1. What are the three parts of a Playwright failure you read first?</summary>

The error line (type and action), the call log (what it waited for and found), and the deepest line in your own code.

</details>

<details><summary>2. The call log says the locator resolved 9 times to `- Rs 200.00` while the test expected `- Rs 799.90`. Timing problem?</summary>

No. The element showed the same value again and again: it is a wrong result or a wrong expectation. Here the expectation is wrong: FIRST10 is capped at Rs 200.

</details>

<details><summary>3. What does `PWDEBUG=1` do?</summary>

Runs headed with the Playwright Inspector, pausing before each action so you can step through, inspect and try locators.

</details>

<details><summary>4. What is in a Playwright trace?</summary>

Every action with timing, DOM snapshots before and after each step, the call log, console messages, network requests and the source line.

</details>

<details><summary>5. Why use `--tracing retain-on-failure` in CI rather than `on`?</summary>

Traces are only kept for failures, where you need them; passing tests do not fill the disk and slow the run.

</details>

<details><summary>6. How can a test catch a JavaScript error that shows nothing on screen?</summary>

Listen to the page's `pageerror` event (and console errors), collect them in a fixture, and assert the list is empty.

</details>

<details><summary>7. Why is automatic rerunning of failed tests risky?</summary>

It hides flaky tests and sometimes real intermittent product bugs, so problems are never fixed.

</details>

<details><summary>8. How do you prove a flaky test is fixed?</summary>

Run it many times (for example 20 to 50) in a row, in random order and in parallel, in the same conditions where it used to fail, with no failures.

</details>

## 10. Interview questions with model answers

<details><summary>1. How do you debug a failing Playwright test?</summary>

Read the error and call log first, then open the trace for that run: step to the failing action, compare the DOM before and after, check console errors and network responses. If I need to experiment, I run it locally with `PWDEBUG=1` or `page.pause()`. Then I classify it (product, test, environment, flaky) and fix it in the right layer.

</details>

<details><summary>2. How do you handle flaky tests?</summary>

Find the root cause instead of re-running: in Playwright usually one-time reads, fixed waits, shared data, order dependence, overlays or environment. Fix with `expect`, independent data and contexts, mocks for third parties. Prove stability with repeated, random-order and parallel runs. Quarantine with a ticket if it cannot be fixed immediately, and track flakiness over time.

</details>

<details><summary>3. A test passes locally but fails in CI. What do you check?</summary>

The CI trace, screenshot and video first. Then headless mode and viewport, slower machines, environment URLs and test data, browser versions (pin Playwright, use the same Docker image), parallel runs sharing data, and missing environment variables or secrets.

</details>

<details><summary>4. Why do Playwright tests not fail with stale element errors?</summary>

Locators are lazy and re-query the DOM every time they are used, so a re-rendered element is found again instead of being a dead reference.

</details>

## 11. Recap

1. Triage first: product bug, test bug, environment or flaky.
2. Read the error, the call log and your deepest line; each common error points to a typical cause.
3. Inspector to step through; trace viewer to replay any run, including CI; video and screenshots for evidence.
4. Listen for JavaScript errors: a page can look fine while it is failing.
5. Fix flakiness at the root, give AI full evidence, and prove fixes with repeated runs.
