# Day 25: Codegen and AI-Assisted Test Generation

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you combine two fast ways to write Playwright tests: **codegen**, which records your clicks as code, and **AI coding assistants** (GitHub Copilot, Claude, ChatGPT), which turn recordings and manual test cases into framework code. You convert your Day 10 manual test cases into Pytest tests. The rule for the whole phase: **always run, read and understand generated code before you keep it.**

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Codegen in depth, kinds of AI coding help, giving AI context, Playwright-specific AI flaws, reviewing generated code, from recording to framework test |
| Hands-on lab | 85 min | Automate 10 manual test cases with codegen and AI; measure time saved; list the flaws |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Record tests with codegen, including assertions, devices and saved logins, and clean them up.
2. Use inline completion (Copilot) and chat assistants for test code.
3. Give AI the right context: framework structure, page objects, fixtures and conventions.
4. Review AI-written Playwright code with a checklist and spot its typical flaws.
5. Turn a codegen recording into a framework test with AI, and measure the time AI saves honestly.

**Before you start.** Day 24 framework working. ShopEasy running at http://127.0.0.1:8000. The [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md) installed (`pip install -r requirements.txt`): it is the framework the AI will write into today. VS Code with GitHub Copilot (free tier available) and/or access to Claude or ChatGPT.

## At work: where today's skill is used

> 🏢 **At work.** A tester at an insurance company uses an AI assistant to write a Playwright test in 2 minutes instead of 30. It runs green. In review, a colleague notices it never actually checks the result, so it would pass even if the claim form was broken. AI makes you faster only if you can review its code; today teaches both.

## 1. Codegen: record a test

> 💡 **In plain words:** codegen is a voice recorder for clicks: you use the site normally and it writes the test code. Treat it as a first draft, then tidy it.

```bash
playwright codegen --target python-pytest http://127.0.0.1:8000/products
```

Two windows open: a browser, and the **Playwright Inspector** showing the code as you click. What to use while recording:

| Toolbar / option | What it does |
| --- | --- |
| Record | Every click, fill and selection becomes a line of code |
| **Pick locator** | Hover any element to see the locator Playwright would use; copy it into a page object |
| **Assert visibility / text / value** | Click an element to add an `expect` line for it |
| Target | Choose `Pytest` so the code is a test function using the `page` fixture |
| `--device "iPhone 13"` | Record on an emulated phone |
| `--viewport-size "1280,720"` | Record at a fixed window size |
| `--save-storage auth.json` | Save cookies and storage at the end (a logged-in state, Day 27) |
| `--load-storage auth.json` | Start the recording already logged in |

Codegen chooses good user-facing locators (`get_by_role`, `get_by_placeholder`, `get_by_text`, `get_by_test_id`). But a recording is a **draft**:

- It has no assertions except the ones you added with the toolbar.
- It repeats setup (login) in every recording and hard-codes data.
- It does not use your page objects or fixtures.
- It sometimes records extra clicks (on a field before typing) that you should delete.

That is exactly where AI helps: "turn this recording into a test that uses my framework".

## 2. Kinds of AI coding help

> 💡 **In plain words:** AI coding tools are a very fast junior pair-programmer: good at drafts, boilerplate and explanations; it still needs a senior (you) to check every line.

| Tool type | Examples | Best for |
| --- | --- | --- |
| Inline completion | GitHub Copilot, Gemini Code Assist | Finishing the line or function you are typing |
| Chat in the editor | Copilot Chat, Claude in VS Code | Explaining, generating a file, refactoring selected code |
| Chat apps | Claude, ChatGPT, Gemini | Larger generation, design discussions, debugging |
| Coding agents | Claude Code, Copilot agent mode | Multi-file changes, running tests and fixing failures |
| Browser agents | Playwright MCP, Playwright Test Agents | An AI that drives a real browser to explore, plan and write tests (Days 43 and 44) |

Tasks AI does well for testers:

- **Generate:** tests from a test case or a codegen recording, page objects from HTML, parametrised data.
- **Explain:** an unfamiliar framework, a regular expression, a Playwright error message.
- **Refactor:** move repeated code into a fixture, a page object or a component; rename for clarity.
- **Debug:** suggest causes of a failure from the error, the call log and the code (Day 26).
- **Convert:** manual steps to code, a codegen recording to a framework test (section 5).

## 3. Give the AI context

AI writes code that fits *your* framework only if it sees your framework. Include:

- The folder structure.
- The relevant page objects and `conftest.py` fixtures.
- Conventions: "use page objects, no locators in tests", "expect for every check", "set data up through the API".
- The manual test case exactly, or the codegen recording.

```
You are an SDET working in our Pytest + Playwright (Python, sync API) framework for ShopEasy,
with the Page Object Model.

Rules:
- Use the fixtures: `customer` (a new customer, with .api for set-up through the API),
  `customer_page` (a browser page already logged in as that customer), `product_factory`.
- Set up data through the API (customer.api.cart.add(...)); test only the behaviour in the UI.
- Use the page objects in framework/pages; if a locator or method is missing, add it to the page
  class with get_by_role, get_by_label or get_by_test_id. No locators or page.goto in tests.
- Test data from framework/data/builders.py: address(pin="060001") changes one field only.
- Check results with expect(...). Never time.sleep, wait_for_timeout, force=True or "networkidle".
- One test per test case; name tests test_<behaviour>. Check the expected result exactly.

Existing code:
<conftest.py> ... </conftest.py>
<framework/pages/checkout_page.py> ... </framework/pages/checkout_page.py>
<framework/data/builders.py> ... </framework/data/builders.py>

Manual test case to automate:
TC-CHK-04: A PIN code starting with 0 is refused
Preconditions: logged in; one product in the cart
Steps: 1. Open checkout 2. Fill a valid address with PIN code 060001 3. Pay with UPI 4. Place order
Expected: "PIN code must be 6 digits and cannot start with 0." under the PIN code box; no order is placed.
```

## 4. Reviewing AI-generated test code

![AI code review steps](../images/d23-ai-code-review.svg)

> 💡 **In plain words:** a test that cannot fail is like a smoke alarm without a battery: it looks reassuring and protects nothing. Always ask "would this test fail if the feature were broken?"

### Common flaws in AI-written Playwright code

| Flaw | Example | Fix |
| --- | --- | --- |
| Fixed waits | `time.sleep(3)`, `page.wait_for_timeout(3000)` | Delete; rely on auto-waiting and `expect` |
| One-time reads in checks | `assert page.inner_text("#cart-total") == "Rs 948.00"` | `expect(cart.total).to_have_text("Rs 948.00")` |
| Old string-selector API | `page.click("#login-button")`, `page.fill("#user-name", "x")` | Locators: `page.get_by_role(...).click()` |
| Skipping actionability | `click(force=True)` | Find out what blocks the click |
| `networkidle` everywhere | `page.wait_for_load_state("networkidle")` | Wait for the element or response you need |
| Invented locators or methods | `#postalCode` when the id is `postal-code`; `page.click_and_wait()` | Check every locator with Pick locator |
| Brittle locators | `nth(3)`, long CSS chains, absolute XPath | Role and name, test id, `filter(has_text=...)` |
| Weak or no assertions | `assert True`, only checking an element exists | Check the exact expected text or value |
| Ignoring the framework | Login and locators written straight into the test | Fixtures and page objects |
| Over-broad `try/except` | Swallows the failure so the test always passes | Remove it |
| Async code in a sync suite | `async def`, `await page.click(...)` | Ask for the sync API |
| Dependent tests | Test 2 assumes Test 1 left an item in the cart | Each test sets up its own data |

### Review checklist

- [ ] It runs, and it fails when the feature is broken (break it on purpose to check).
- [ ] Every locator exists and is unique (checked with Pick locator).
- [ ] It follows the framework: page objects, fixtures, `expect`, no fixed waits.
- [ ] The assertion matches the expected result exactly.
- [ ] I can explain every line.

**"Make the test fail on purpose" is the most important check.** A test that passes even when the feature is broken is worse than no test, because it gives false confidence.

## 5. From recording to framework test

A real round trip on ShopEasy. A typical codegen recording of TC-CHK-04:

```python
def test_example(page: Page) -> None:
    page.goto("http://127.0.0.1:8000/products")
    page.get_by_role("link", name="Log in").click()
    page.get_by_label("Email").click()
    page.get_by_label("Email").fill("asha@shopeasy.test")
    page.get_by_label("Password").click()
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    page.get_by_label("Search products").fill("mouse")
    page.get_by_role("button", name="Search").click()
    page.get_by_role("button", name="Add to cart").click()
    page.get_by_test_id("cart-link").click()
    page.get_by_role("link", name="Proceed to checkout").click()
    page.get_by_label("Full name").fill("Asha Rao")
    page.get_by_label("Mobile number").fill("9876543210")
    page.get_by_label("Address", exact=True).fill("12 MG Road")
    page.get_by_label("City").fill("Bengaluru")
    page.get_by_label("PIN code").fill("060001")
    page.get_by_label("State").select_option("Karnataka")
    page.get_by_label("UPI ID").fill("asha@okbank")
    page.get_by_role("button", name="Place order").click()
    expect(page.get_by_test_id("error-pin")).to_contain_text("PIN code must be 6 digits and cannot start with 0.")
```

Good locators, but: a shared account (Asha) that other tests also use, a search and a click to fill the cart, extra clicks, hard-coded data, and no check that the order was *not* placed. With the section 3 prompt, the reviewed version in the real-time framework (`tests/ui/test_checkout.py`) is:

```python
@pytest.fixture
def checkout(customer, customer_page, product_factory):
    """Something in the cart (via the API), then the checkout page in the browser."""
    def open_with(price=999.0):
        product = product_factory(price=price)
        ok(customer.api.cart.add(product["id"]))
        return CheckoutPage(customer_page).open()
    return open_with


@pytest.mark.parametrize("field, value, message", [
    ("full_name", "", "Enter your full name (letters only)."),
    ("phone", "12345", "Enter a 10-digit mobile number starting with 6, 7, 8 or 9."),
    ("pin", "012345", "PIN code must be 6 digits and cannot start with 0."),
    ("state", "", "Choose a state."),
], ids=["name", "phone", "pin", "state"])
def test_field_errors_are_shown_next_to_the_field(checkout, field, value, message):
    form = checkout().fill_address(builders.address(**{field: value})).choose_payment(builders.upi())
    form.place_order_button.click()
    expect(form.error(field)).to_have_text(message)
    expect(form.page).to_have_url(re.compile(r"/checkout$"))       # no order was placed
```

Four test cases in one test, a fresh customer and product every time, the cart filled through the API in milliseconds, and a second check for the part of the expected result the recording missed. Run it: `pytest tests/ui/test_checkout.py -k field_errors`.

## 6. Measuring time saved

Track honestly: time to write manually vs time to prompt, review and fix.

| Test case | Manual time (min) | AI: prompt + review + fix (min) | Flaws found in AI code |
| --- | --- | --- | --- |

Typical result: big savings on repetitive tests and page objects; little or none on tricky waits or unusual flows.

## 7. Hands-on lab: automate 10 ShopEasy test cases with codegen and AI (85 min)

Work in the real-time framework (`Real-Time-Project/shopeasy-playwright-framework`), in a new file `tests/ui/test_my_checkout.py`. The rules come from [requirements.md](../../Real-Time-Project/docs/requirements.md) (REQ-CHK and REQ-CART).

1. TC-CHK-01: A complete UPI order shows "Thank you! Your order ... is placed."
2. TC-CHK-02: An order with two products lists both on the order page
3. TC-CHK-03: A mobile number starting with 5 is refused
4. TC-CHK-04: A PIN code starting with 0 is refused
5. TC-CHK-05: The state is required
6. TC-CHK-06: A card number that fails the Luhn check is refused
7. TC-CHK-07: Cash on delivery is refused for Rs 5,000 or more
8. TC-CHK-08: Total = subtotal - discount + delivery
9. TC-CHK-09: Express delivery adds Rs 149
10. TC-CHK-10: The cart is empty after the order

### Step 1 (10 min)

Write TC-CHK-01 yourself, without AI or codegen, and time it.

### Step 2 (15 min)

Record TC-CHK-03 and TC-CHK-07 with codegen, adding assertions with the toolbar. Then ask AI to turn both recordings into framework tests with the section 3 prompt.

### Step 3 (40 min)

Generate the rest with AI from the manual test cases. For each: run it, apply the checklist, break it on purpose, fix it, and log time and flaws.

### Step 4 (10 min)

Ask AI to refactor: "Find duplication in these tests and suggest fixtures, page methods or data builders to remove it." Apply the good suggestions.

### Step 5 (10 min)

Compare with the framework's own tests, which already cover most of these cases:

<details><summary>Where the framework tests each case</summary>

| Case | Existing test |
| --- | --- |
| TC-CHK-01 | `tests/ui/test_checkout.py::test_place_order_with_upi` |
| TC-CHK-02 | Not covered yet: write it (hint: `OrderPage.items`) |
| TC-CHK-03, 04, 05 | `test_field_errors_are_shown_next_to_the_field[phone/pin/state]` |
| TC-CHK-06 | `test_invalid_card_number` |
| TC-CHK-07 | `test_cash_on_delivery_refused_from_5000` |
| TC-CHK-08 | `tests/ui/test_cart.py::test_totals_add_up` |
| TC-CHK-09 | `tests/ui/test_cart.py::test_express_delivery` |
| TC-CHK-10 | `tests/api/test_orders_api.py::test_place_order_with_upi` (checks the cart through the API) |

</details>

Share your time and flaw table with the class. Which flaw type was most common? Did codegen or AI save more time?

## 8. Assignment (due before Day 26)

1. Finish all 10 tests, all passing, each one checked by breaking it on purpose.
2. Submit your time and flaw table with a half-page conclusion: where did AI and codegen save time, and where did they cost time?
3. Record the three ShopEasy login errors (wrong password, unknown email, locked account) with codegen, ask AI to turn them into one parametrised framework test, and compare with `tests/ui/test_login.py::test_login_errors`.

## 9. Quiz

<details><summary>1. What does codegen give you, and what does it not?</summary>

It gives a runnable draft with good user-facing locators. It does not add assertions (unless you use the toolbar), page objects, fixtures, or test data from files.

</details>

<details><summary>2. Why paste your page objects and conftest into the prompt?</summary>

So the AI uses your existing methods and fixtures instead of inventing its own and putting locators in the tests.

</details>

<details><summary>3. What is the single most important check for a generated test?</summary>

Break the feature or expected value on purpose and confirm the test fails. A test that cannot fail is useless.

</details>

<details><summary>4. Name four flaws typical of AI-written Playwright code.</summary>

Any four of: `wait_for_timeout` or `time.sleep`, one-time reads in assertions, old `page.click(selector)` API, `force=True`, `networkidle`, invented locators, brittle `nth()` locators, weak assertions, ignoring the framework, broad `try/except`, async code in a sync suite, dependent tests.

</details>

<details><summary>5. Your AI added `page.wait_for_timeout(10000)` before checking a message. What is wrong?</summary>

It is a fixed pause: slow when the page is fast, and still flaky when the page is slower than 10 seconds. Delete it and check with `expect(message).to_be_visible()` (or `to_have_text`), which retries until the message appears.

</details>

<details><summary>6. Is it acceptable to commit AI-generated code you do not fully understand?</summary>

No. You must be able to explain every line; you own the code and its failures.

</details>

## 10. Interview questions with model answers

<details><summary>1. How do you use AI tools like Copilot in test automation?</summary>

For turning manual cases and codegen recordings into framework tests, generating page objects, explaining code and errors, and refactoring duplication. I give it my framework context and conventions, then run, read and break every generated test before committing.

</details>

<details><summary>2. How do you use Playwright codegen in a real project?</summary>

To explore a new flow and get good locators quickly, with the Pick locator tool and the assertion toolbar. I never commit the recording as it is: I move locators into page objects, replace login steps with fixtures, move data to files and add the missing assertions.

</details>

<details><summary>3. What risks come with AI-generated test code?</summary>

False confidence from tests that cannot fail, outdated or invented APIs, fixed waits, brittle locators, security issues such as hard-coded credentials, and code nobody understands. I mitigate with review checklists, mutation-style checks (break it on purpose) and code review.

</details>

<details><summary>4. How do you keep AI-generated tests maintainable?</summary>

AI writes into the framework, never around it: it gets the page objects, fixtures and rules as context, new locators go into page objects, data goes into files, and every test uses `expect`. Each generated test is reviewed, broken on purpose and run several times before it is merged, and the team's code review treats it like any human-written code.

</details>

## 11. Recap

1. Codegen records good locators and a draft; you add structure and assertions.
2. AI turns recordings and manual cases into framework code if you give it your framework as context.
3. Watch for Playwright-specific AI flaws: fixed waits, one-time reads, `force=True`, `networkidle`, invented locators.
4. Break each test on purpose: it must fail when it should.
5. Turn recordings into framework tests, and measure time saved honestly.
