# AI-assisted coding demo (Day 21) and AI code review (Day 25)

Start from a codegen recording (`playwright codegen --target python-pytest https://www.saucedemo.com`) or from a manual test case. Either way, the AI needs your framework as context, and you review every line.

## 1. The prompt (with framework context)

```
You are an SDET working in a Pytest + Playwright (Python) framework with the Page Object Model.
Rules:
- Tests use the fixtures `inventory` (already logged in, returns InventoryPage) and page objects.
- No raw locators or page.goto in tests; if a page method is missing, add it to the page class.
- Use expect(...) assertions. Never time.sleep. One test per test case.
Existing code: <paste pages/pages.py and conftest.py>

Automate this manual test case:
TC-CHK-04: Tax is 8% of the item total. Preconditions: logged in, Backpack ($29.99) and
Bike Light ($9.99) in cart. Steps: open cart, Checkout, enter Asha / Rao / 560001, Continue.
Expected: "Item total: $39.98", "Tax: $3.20", "Total: $43.18".
```

## 2. A typical AI draft, with its flaws

[ai_generated_draft.py](ai_generated_draft.py) is a realistic AI answer **without** the framework context. It is not collected by Pytest (no `test_` file name). Review it live with the checklist:

| Line | Flaw | Why it matters |
| --- | --- | --- |
| `time.sleep(3)` | Sleep instead of auto-wait | Slow and still flaky |
| `page.goto(...)` + login in the test | Ignores fixtures and page objects | Duplicated code; breaks the framework design |
| `#checkout_button` | Invented locator (real id is `checkout`) | Test fails with a timeout |
| `assert "Total" in text` | Weak assertion | Passes even when the total is wrong |
| `try/except: pass` around Finish | Swallows failures | Test can never fail: false confidence |
| `assert tax == item_total * 0.08` | Float compare without rounding | Fails on 3.1984 vs 3.2 |

## 3. Reviewed version

The fixed test is `test_complete_checkout_with_correct_total` in [tests/test_shopping.py](../tests/test_shopping.py), plus this one if you add it:

```python
def test_tax_is_eight_percent(inventory):
    checkout = (inventory.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bike Light")
                .open_cart().checkout().fill_details("Asha", "Rao", "560001"))
    expect(checkout.item_total).to_have_text("Item total: $39.98")
    expect(checkout.tax).to_have_text("Tax: $3.20")
    expect(checkout.total).to_have_text("Total: $43.18")
```

**Break it on purpose:** change `$3.20` to `$3.21` and confirm the test fails. A test that cannot fail is useless.

## 4. Time log (fill in live)

| Test case | Manual coding (min) | AI: prompt + review + fix (min) | Flaws found |
| --- | --- | --- | --- |
| TC-CHK-04 | | | |

## 5. AI code review prompt (Day 25)

```
You are a senior SDET reviewing a Pytest + Playwright framework. Review for:
1 naming, 2 duplication, 3 reliability (sleeps, weak assertions, dependent tests, brittle locators),
4 security (credentials in code, auth files committed, secrets in logs), 5 structure
(assertions in page objects, locators in tests). List findings as: file, function, issue, why, fix.
Do not rewrite whole files.
<files> pages/pages.py, conftest.py, tests/*.py </files>
```

Expected findings on this project (decide fix or explain): password `secret_sauce` in code (fine for a public demo; real projects use environment variables), `auth/` must be in `.gitignore` (it is), `BASE_URL` hard-coded in pages (move to config for multiple environments).
