# Phase 3 Demo: Python, Playwright and Pytest Framework (Days 15-20)

A complete, runnable Playwright + Pytest framework for Sauce Demo, built with the Page Object Model, plus first scripts (Day 17) and practice tests for auto-waiting, dropdowns, dialogs, frames, tabs, uploads and downloads (Day 18). Run it live, break it live, and let students copy it as the base of their own framework. Phase 4 adds the advanced features (saved login, network mocking, emulation, tracing, AI help) on top of the same ideas.

## Concept → code map

| Day | Concept | Where to show it |
| --- | --- | --- |
| 15 | Variables, strings, lists, dicts, conditions, loops | [python_basics/day15_basics.py](python_basics/day15_basics.py); list sorting check in [tests/test_inventory.py](tests/test_inventory.py) |
| 16 | Functions, classes, inheritance, exceptions, CSV/JSON/Excel | [python_basics/day16_oop_and_files.py](python_basics/day16_oop_and_files.py), [utils/data_reader.py](utils/data_reader.py) |
| 17 | `sync_playwright`, browser, page, `goto`, user-facing locators, `fill`, `click`, `expect` | [scripts/day17_first_script.py](scripts/day17_first_script.py), [scripts/day17_login_script.py](scripts/day17_login_script.py) |
| 18 | Auto-waiting, web-first assertions, dropdowns, checkboxes, dialogs, frames, tabs, hover, drag and drop, upload, download, strict mode | [tests/test_playground.py](tests/test_playground.py) |
| 19 | pytest-playwright fixtures (`page`, `browser_context_args`, `base_url`), conftest, parametrize, markers, screenshots, reports | [conftest.py](conftest.py), [pytest.ini](pytest.ini), all tests |
| 20 | POM, small BasePage, components, config, logging, data-driven tests | [pages/](pages/), [utils/](utils/), [config/config.json](config/config.json), [data/](data/) |

## Project layout

```
Phase-3-Playwright-Pytest-Framework/
├── config/config.json          base URL, playground URL, timeout, user names (env vars override)
├── data/                       login_errors.csv, checkout_errors.json
├── pages/                      BasePage, Header component, Login, Inventory, Cart, Checkout pages
├── utils/                      config reader, data reader, logger
├── scripts/                    Day 17 scripts without Pytest
├── tests/                      login, inventory, cart, checkout, playground (Day 18)
├── python_basics/              Day 15 and 16 scripts
├── conftest.py                 base_url, data-test ids, logged-in fixtures, screenshot in the HTML report
├── pytest.ini                  markers (smoke, regression, playground) and Playwright options
└── requirements.txt
```

## Setup

```bash
cd "Phase-3-Playwright-Pytest-Framework"
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium firefox webkit     # downloads the browsers Playwright drives
```

## Live demo steps

### 1. Python basics (Days 15-16, 14 min)

```bash
python python_basics/day15_basics.py
python python_basics/day16_oop_and_files.py
```

Walk through the output: page text to number, sorted-list check, boundary loop, mobile validation, classes with inheritance, exception handling, and the same `read_data` used by the framework.

### 2. First scripts and locators (Day 17, 15 min)

```bash
python scripts/day17_first_script.py
python scripts/day17_login_script.py
playwright codegen https://www.saucedemo.com
```

In the scripts, point at `with sync_playwright()`, `launch`, `new_page`, `goto`, then `get_by_placeholder` and `get_by_role`: we find elements the way a user sees them. In codegen, click **Pick locator** and hover over the cart icon, a product name and the Login button: Playwright suggests the locator it would use. Then open DevTools (F12) and show the same elements in the DOM.

### 3. First run: smoke tests with the browser visible (Days 17, 19, 10 min)

```bash
pytest -m smoke --headed --slowmo 500
```

Students watch the browser log in, add to cart and check out. Point at the `page` fixture: a fresh browser context per test, closed even when a test fails. Nobody wrote that fixture: pytest-playwright provides it.

### 4. The full suite with a report (Day 19, 10 min)

```bash
pytest -m "smoke or regression" --html=reports/report.html --self-contained-html
pytest -m smoke --browser firefox --browser webkit     # same tests, two more browser engines
```

Open `reports/report.html`. Show the parametrised tests: `test_login_errors[locked_user]`, `[wrong_password]`... each row of `data/login_errors.csv` is a separate test. Open `reports/test_run.log` to show the logger.

### 5. Auto-waiting and tricky elements (Day 18, 15 min)

```bash
pytest -m playground --headed
```

Walk through `tests/test_playground.py`: no sleeps, no wait helpers. Then, in `test_auto_wait_for_element_that_appears_later`, replace the `expect(...)` line with `assert page.locator("#finish").inner_text(timeout=1000) == "Hello World!"`, run it, and watch it fail: a plain read checks once; `expect` keeps checking. Finish with `test_strict_mode_refuses_ambiguous_locator`: Playwright refuses to click when a locator matches two elements.

### 6. The Page Object Model (Day 20, 14 min)

Open `tests/test_checkout.py` next to `pages/checkout_page.py`. Tests read like test cases; locators live only in pages. Change one locator in `checkout_page.py` and show that one fix repairs every checkout test. Show `pages/components.py`: the header exists on every page, so it is written once.

### 7. Speed and configuration (Day 20, 5 min)

```bash
pytest -n 4                                            # 4 workers in parallel
BASE_URL=https://www.saucedemo.com pytest -m smoke     # PowerShell: $env:BASE_URL="https://www.saucedemo.com"; pytest -m smoke
```

## Break it on purpose

| Break | Command / change | What students see |
| --- | --- | --- |
| Wrong expected text | In `data/login_errors.csv`, add an `x` to one expected message | `expect` retries for 10 s, then shows expected vs received; screenshot in `test-results/` and in the HTML report |
| Wrong locator | Change `shopping-cart-badge` to `shopping-cart-badges` in `pages/components.py` | `test_add_one_item_updates_badge` times out with "waiting for get_by_test_id(...)" |
| No retry | Step 5 above | Fails although the page is correct, just slow |
| Ambiguous locator | In `LoginPage`, change `get_by_role("button", name="Login")` to `locator("input")` | Strict mode violation: 3 elements match |
| Wrong sort expectation | Change `reverse=True` to `False` for "Name (Z to A)" | The assertion shows the actual list |

After each break, open the HTML report and the screenshot: that is how you investigate in real life.

## Student exercises (make it your own)

1. Add a `ProductPage` (product detail) and test that its price matches the inventory price.
2. Add a test for "Reset App State" in the menu (the `Header` component already has the link).
3. Read the checkout data from an Excel file (`read_data("checkout.xlsx", sheet="Errors")`).
4. Point the framework at another site (https://automationexercise.com): new pages, same structure.
