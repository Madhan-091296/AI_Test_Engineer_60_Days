# Phase 4 Demo: Advanced Playwright and AI-Assisted Automation (Days 21-25)

A runnable Playwright + Pytest framework for Sauce Demo that goes beyond the Phase 3 basics: AI-assisted test writing with codegen, five deliberately broken tests for debugging with the trace viewer, JavaScript error capture, saved login state, browser contexts and emulation, network mocking and HAR replay, parallel runs and Allure reports.

The Phase 6 MCP server and regression pipeline, and the Phase 8 CI pipeline and Docker image, run this project. Keep its folder name and its `smoke`, `regression` and `network` markers.

## Concept → code map

| Day | Concept | Where to show it |
| --- | --- | --- |
| 21 | Codegen, AI code generation with framework context, reviewing AI code, from recording to framework test | [ai_assisted/README.md](ai_assisted/README.md), [ai_assisted/ai_generated_draft.py](ai_assisted/ai_generated_draft.py) |
| 22 | Failure triage, Playwright errors, Inspector, trace viewer, video, JavaScript errors, flaky causes, repeat runs | [broken_examples/test_broken.py](broken_examples/test_broken.py), [tests/test_console.py](tests/test_console.py), `page_errors` in [conftest.py](conftest.py) |
| 23 | Browser, context and page; two users; tabs; saved login (`storage_state`); devices; geolocation, locale, time zone, dark mode, clock, offline, HTTP auth | [conftest.py](conftest.py) `auth_state`, [tests/test_advanced.py](tests/test_advanced.py), [tests/test_emulation.py](tests/test_emulation.py) |
| 24 | Block, mock and modify responses; wait for responses; HAR record and replay; parallel and cross-browser runs | [tests/test_network.py](tests/test_network.py), step 7 below |
| 25 | Framework v1: POM + data-driven + fixtures + saved login + reports (HTML, Allure); AI code review | whole project, [ai_assisted/README.md](ai_assisted/README.md) section 5 |

## Setup

```bash
cd "Phase-4-Playwright-Framework"
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium firefox webkit
```

For the Allure report viewer (Day 25), install the Allure command-line tool (needs Java): https://allurereport.org/docs/install/

## Live demo steps

### 1. Record a test with codegen and improve it with AI (Day 21, 15 min)

```bash
playwright codegen --target python-pytest https://www.saucedemo.com
```

Log in and add an item. Use the toolbar's **Assert visibility** and **Assert text** buttons to add checks while recording. Show the generated code: good role-based locators, but everything hard-coded and no page objects. Then follow [ai_assisted/README.md](ai_assisted/README.md): give the AI the framework as context and ask it to turn the recording into a framework test.

### 2. Run the suite and watch it (Day 21, 5 min)

```bash
pytest -m smoke --headed --slowmo 500
pytest                                   # everything, headless
```

### 3. Debug five broken tests (Day 22, 30 min)

```bash
pytest broken_examples
```

Five tests fail. For each, students classify it (product bug, test bug, timing, order dependence) before looking at the code. Then open the trace of the checkout test (traces are kept for failed tests, see `pytest.ini`):

```bash
playwright show-trace test-results/broken-examples-test-broken-py-test-5-checkout-total-chromium/trace.zip
```

Step through the actions, look at the DOM snapshot before and after each step, the console and the network tabs, and find the cause: the test expects the Backpack-only total, but it also added the Bolt T-Shirt (test bug, not product bug).

Then step through one test live with the **Playwright Inspector**:

```bash
PWDEBUG=1 pytest broken_examples -k wrong_locator     # PowerShell: $env:PWDEBUG="1"; pytest broken_examples -k wrong_locator
```

<details><summary>Answers</summary>

1. Test bug: the id is `user-name`, not `username`.
2. Timing: `inner_text()` reads once; use `expect(page.locator("#finish")).to_have_text("Hello World!")`.
3. Test bug: Z to A needs `sorted(names, reverse=True)`.
4. Order dependence: every test gets a new context; `test_4b` must log in and add its own item.
5. Test bug: Backpack ($29.99) + Bolt T-Shirt ($15.99) total is $49.66, not $32.39.

</details>

Prove a fix is stable: `pytest tests/test_shopping.py -k checkout --count=10` (uses pytest-repeat).

### 4. Errors the user never sees (Day 22, 5 min)

```bash
pytest tests/test_console.py -v
```

`error_user` adds a T-shirt and the page looks normal, but the browser reports `Failed to add item to the cart.` The `page_errors` fixture collects these errors so any test can assert there are none.

### 5. Saved login and contexts (Day 23, 10 min)

In `conftest.py`, `auth_state` logs in once per run and saves the cookies; `inventory` reuses them, so most tests skip the login page. Then run:

```bash
pytest tests/test_advanced.py --headed
```

Two users in the same browser with separate carts; an iPhone 13; a new tab.

### 6. Emulation (Day 23, 10 min)

```bash
pytest tests/test_emulation.py -v
```

Walk through each test: a location in Bengaluru with no permission pop-up, German number format and Indian time zone, dark mode, a fixed clock on 31 December, offline mode, and a login box answered with `http_credentials`.

### 7. Network control (Day 24, 15 min)

```bash
pytest -m network --headed
```

Images blocked, yet shopping works. An API response replaced with "Strawberry". A real response with one fruit added. A HAR recording edited and replayed with the server never called. Change the mock to `route.fulfill(status=500)` and watch what the page shows (a real tester question: is there an error message?).

### 8. Speed and browsers (Day 24, 5 min)

```bash
pytest -n 4                              # 4 workers in parallel
pytest -m smoke --browser chromium --browser firefox --browser webkit
pytest -m smoke --browser-channel chrome # the branded Google Chrome instead of Chromium
pytest --durations=5                     # slowest tests
```

### 9. Reports (Day 25, 10 min)

```bash
pytest --html=reports/report.html --self-contained-html
pytest --alluredir=reports/allure
allure serve reports/allure
```

Break one test on purpose and open the Allure report: the failure has a screenshot and the URL attached (the hook at the end of `conftest.py`).

### 10. AI code review (Day 25, 15 min)

Follow [ai_assisted/README.md](ai_assisted/README.md) section 5: run the code review prompt on the whole project and decide on each finding.

## Break it on purpose

| Break | What students learn |
| --- | --- |
| Remove `set_test_id_attribute` from `conftest.py` | `get_by_test_id("error")` stops matching: why the test-id attribute must be configured |
| Change `expect(...).to_have_text("2")` to `"3"` in the cart test | `expect` retries for 5 s, then shows expected vs received |
| Delete the `permissions=` argument in `test_geolocation` | The location never arrives: the browser waits for a permission nobody grants |
| In `test_record_and_replay_with_har`, replay without editing the HAR | The test cannot prove the page used the file: why the edit step exists |
| Run `pytest -n 4` with a test that shares data | Parallel-only failures (Day 22) |

## Student exercises (make it your own)

1. Add a `ProductPage` and test the product detail page for every product (parametrised).
2. Save a second login state for `problem_user` and write a test that compares its product images with `standard_user`'s.
3. Mock the fruits API to return an empty list and decide what the page should show; write the test.
4. Record three flows on https://the-internet.herokuapp.com with codegen, turn them into framework tests with AI, and compare the recording and the final test: lines of code, assertions added, locators moved into page objects.
