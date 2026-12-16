# Framework guide

How the framework works, layer by layer, and how to add to it. Read it with the code open.

## 1. A test run, step by step

1. Pytest reads `pytest.ini` (markers, default options) and the root `conftest.py`.
2. The first test that needs the app asks for `app_url`. The session fixture starts ShopEasy with `framework/utils/app_server.py` on a free port with an empty temporary database and waits for `/api/health`. With `-n 4`, each of the 4 workers does this once, for its own app.
3. `base_url` hands the address to pytest-playwright, so pages can `goto("/cart")`.
4. Each test gets fresh data from fixtures (`customer`, `product_factory`), works through page objects or the API client, and checks results with `expect` or `assert`.
5. On failure, the hook at the end of `conftest.py` attaches a screenshot and the URL to the reports; pytest-playwright keeps the trace.
6. At the end, the products a test created are deleted and the app is stopped.

## 2. The layers

| Layer | Example | Rule |
| --- | --- | --- |
| Tests | `tests/ui/test_cart.py` | What to check, in business words. No raw locators, no URLs except paths |
| Page objects | `framework/pages/cart_page.py` | How to use a page: locators and actions. No assertions |
| Components | `framework/pages/components/header.py` | Parts on every page, written once |
| API client | `framework/api/client.py` | One method per endpoint; returns the raw response |
| Data | `framework/data/builders.py` | Valid data by default; tests change only what they test |
| Fixtures | `conftest.py` | Set-up and clean-up; the only place that knows how users log in |
| Config | `config/settings.py` | Every setting in one place; environment variables win |

## 3. Add a UI test (worked example)

Requirement REQ-CART-01 says the quantity can be at most 10. Is that also true in the cart page's dropdown?

1. Is there a page object method? `CartPage.set_quantity(name, quantity)` exists. If not, add the locator and method to the page object first.
2. Set up through the API, check in the UI:

```python
def test_quantity_dropdown_stops_at_10(customer, customer_page, product_factory):
    product = product_factory(stock=50)
    ok(customer.api.cart.add(product["id"], 1))
    cart = CartPage(customer_page).open()
    options = cart.page.get_by_label(f"Quantity for {product['name']}").locator("option")
    expect(options).to_have_count(10)
```

3. Run it alone, then with the file, then in parallel: `pytest -k dropdown`, `pytest tests/ui/test_cart.py`, `pytest -n 4`.
4. Break it on purpose (expect 9) and see it fail. Put it back.
5. Add the test name to [../../docs/traceability.md](../../docs/traceability.md).

## 4. Add an API test

```python
def test_patch_needs_a_valid_quantity(customer, product_factory):
    product = product_factory()
    ok(customer.api.cart.add(product["id"]))
    response = customer.api.cart.set_quantity(product["id"], 0)
    assert response.status == 422
    assert response.json()["error"] == {"code": "invalid_quantity", "message": "Quantity must be from 1 to 10.",
                                         "field": "quantity"}
```

Use `ok(response)` only for set-up steps; in the test itself, check the status and body yourself so a failure says exactly what was wrong.

## 5. Add a page object

```python
class WishlistPage(BasePage):
    PATH = "/wishlist"

    def __init__(self, page):
        super().__init__(page)
        self.items = page.get_by_test_id("wishlist-item")
        self.empty = page.get_by_text("Your wishlist is empty")

    def remove(self, product_name: str):
        self.items.filter(has_text=product_name).get_by_role("button", name="Remove").click()
        return self
```

Locator order: `get_by_role` with a name, `get_by_label`, `get_by_placeholder`, `get_by_text`, then `get_by_test_id`. Use `exact=True` when one label is part of another ("Bank" and "Net banking").

## 6. Lessons from building this framework

These really happened while the suite was written; each is now a rule:

| What happened | Rule |
| --- | --- |
| `get_by_label("UPI")` matched the UPI radio button and the "UPI ID" box: strict mode violation | Use the role (`get_by_role("radio", name="UPI")`) or `exact=True` |
| After clicking "Place order" the button's name changed to "Placing order...", so `get_by_role("button", name="Place order")` found nothing | Locators search again every time; look for the element by its current name |
| Waiting for the URL `**/products` passed or failed at random: the page adds `?q=...` a moment later | Wait for something the user sees (`expect(header.user_name).to_have_text(...)`), not for a URL that can still change |
| A product appeared twice after a fast search | It was a real race condition in the app (BUG-003). Read strict-mode errors before "fixing" the locator |
| A return on day 14 was refused | A real boundary bug (BUG-002), found by testing the limit itself |

## 7. Debugging a failure

1. Read the error and call log in the terminal.
2. Open the trace: `playwright show-trace test-results/<folder>/trace.zip`.
3. Run the single test headed: `pytest -k <name> --headed --slowmo 500`, or step through it: `PWDEBUG=1 pytest -k <name>`.
4. Look at the app's log: the server writes to `server.log` in the temporary folder printed when start-up fails.
5. Run it 10 times to check for flakiness: `pytest -k <name> --count 10` (needs pytest-repeat) or `-n 4` several times.

## 8. Continuous integration

[../../ci/github-actions.yml](../../ci/github-actions.yml) runs the developers' unit tests and the smoke suite on every push and pull request, and the full suite in Chromium, Firefox and WebKit every night, uploading reports and traces. Visual tests need baselines made in the CI container, so they are run where the baselines live (see Day 28 of the course).
