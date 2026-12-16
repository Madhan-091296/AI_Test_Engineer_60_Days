# Module 2: BDD with pytest-bdd and Gherkin

AI Test Engineer Course · Industry Skills Modules · Take after Day 32

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Many automation job postings ask for "BDD with Cucumber/Gherkin" or "pytest-bdd". BDD (behaviour-driven development) writes tests as examples in plain English that business people, developers and testers agree on **before** the code is written. Today you write Gherkin feature files for ShopEasy and connect them to Playwright with pytest-bdd, reusing the page objects of your framework.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | BDD and the three amigos, Gherkin keywords, good and bad scenarios, pytest-bdd, Cucumber |
| Hands-on lab | 100 min | 14 scenarios in three feature files, run with Playwright; tags; a failing step; bugs mode |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain BDD, the three amigos meeting, and when BDD helps or hurts.
2. Write Gherkin: Feature, Background, Scenario, Scenario Outline with Examples, Given/When/Then/And, tags, data tables.
3. Write declarative scenarios (what) instead of imperative scripts (how).
4. Connect steps to Playwright with pytest-bdd: `scenarios()`, `@given/@when/@then`, `parsers.parse`, `target_fixture`.
5. Reuse page objects under the steps, and run scenarios by tag.
6. Map pytest-bdd to Cucumber (Java/JavaScript) and Behave, so you can work in any of them.

**Before you start.** Days 23 (pytest) and 24 (page objects) done. `pip install pytest-bdd allure-pytest`.

## At work: where today's skill is used

> 🏢 **At work.** An insurance company's product owner, developer and tester meet for 20 minutes before each story (the "three amigos"). They write examples together: "Given a driver aged 17, when they ask for a quote, then they are told the minimum age is 18". Two of the examples showed the developer had misunderstood the age rule: a bug fixed before a line of code existed. The examples became the automated acceptance tests, and the product owner reads the test report because it is written in their language.

## 1. What BDD is (and is not)

> 💡 **In plain words:** BDD is agreeing on examples before building. "10% off, up to Rs 200" is a rule; "a Rs 3,499 keyboard gets Rs 200 off, not Rs 349.90" is an example everyone can check. Examples catch misunderstandings that rules hide.

The BDD cycle:

1. **Discover**: the three amigos (business, development, testing) talk through a story and write concrete examples.
2. **Formulate**: the examples are written in Gherkin, the shared language.
3. **Automate**: testers or developers connect each step to code; the scenarios become living documentation that fails when behaviour changes.

BDD is **not** "writing tests in Gherkin". If nobody from the business reads or writes the scenarios, Gherkin only adds a layer between you and your code. Use it when:

| BDD helps | BDD hurts |
| --- | --- |
| Business rules with many cases (prices, discounts, eligibility, insurance, banking) | Pure UI checks (layout, a button's colour) |
| Product owners or analysts who read and review scenarios | No one outside QA will read the feature files |
| Regulated work where you must show which rule each test proves | Tiny teams moving very fast |

## 2. Gherkin

```gherkin
@cart
Feature: FIRST10 coupon
  As a first-time customer
  I want 10% off my first order, up to Rs 200
  So that I am encouraged to place my first order

  Background:
    Given I am logged in as a new customer

  @smoke
  Scenario: A small first order gets the full 10%
    Given my cart has 1 "Wireless Mouse"
    When I apply the coupon "FIRST10"
    Then the discount is "- Rs 79.90"
    And the total is "Rs 719.10"

  Scenario Outline: The discount is 10% but never more than Rs 200
    Given my cart has <quantity> "<product>"
    When I apply the coupon "FIRST10"
    Then the discount is "<discount>"
    And the total is "<total>"

    Examples:
      | product             | quantity | discount    | total       |
      | Wireless Mouse      | 2        | - Rs 159.80 | Rs 1,438.20 |
      | Mechanical Keyboard | 1        | - Rs 200.00 | Rs 3,299.00 |
```

| Keyword | Meaning |
| --- | --- |
| `Feature` | one capability; the text under it (As a / I want / So that) is the user story |
| `Background` | steps run before **every** scenario in the file |
| `Scenario` | one example of behaviour |
| `Given` | the starting situation (set-up) |
| `When` | the one action under test |
| `Then` | the expected outcome (the assertion) |
| `And`, `But` | continue the previous kind of step |
| `Scenario Outline` + `Examples` | one scenario run once per table row; `<name>` is replaced by the column value |
| `@tag` | labels for choosing what to run (`@smoke`, `@cart`) |
| Data table | a `| table |` under a step, passed to that step as rows |

## 3. Writing good scenarios

> 💡 **In plain words:** write the scenario as the business would explain it on the phone, not as a robot clicking buttons.

**Imperative (bad): describes clicks**

```gherkin
Scenario: Coupon
  Given I open "http://127.0.0.1:8000/login"
  And I type "asha@shopeasy.test" in the "Email" field
  And I type "Passw0rd!" in the "Password" field
  And I click the "Log in" button
  And I click "Add to cart" on the "Wireless Mouse" card
  And I click the cart icon
  And I type "FIRST10" in "Coupon code"
  And I click "Apply"
  Then the element "summary-discount" has text "- Rs 79.90"
```

**Declarative (good): describes behaviour**

```gherkin
Scenario: A small first order gets the full 10%
  Given I am logged in as a new customer
  And my cart has 1 "Wireless Mouse"
  When I apply the coupon "FIRST10"
  Then the discount is "- Rs 79.90"
```

Rules of thumb:

1. **One When per scenario**: one behaviour, one reason to fail.
2. **Business words, no locators, no URLs**: if the page is redesigned, the scenario should not change.
3. **Concrete examples**: "Rs 3,499 gets Rs 200 off", not "a large order gets the maximum discount".
4. **Independent scenarios**: each creates its own data (a new customer), so any scenario can run alone or in parallel.
5. **Short**: 3 to 7 steps. A long scenario is usually a test script in disguise.
6. **Boundaries in Examples tables**: one row just under a limit, one on it, one over (Day 3's boundary value analysis).

## 4. pytest-bdd: connecting steps to code

> 💡 **In plain words:** each Gherkin line is matched to a Python function by its text; pytest-bdd turns each scenario into a normal pytest test, so fixtures, markers, reports and xdist all keep working.

```python
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("coupon.feature")              # every scenario in the file becomes a pytest test


@given(parsers.parse('my cart has {quantity:d} "{product}"'))
def cart_has(api, customer, product_ids, quantity, product):
    api.post("/api/cart/items", headers=customer["headers"],
             data={"product_id": product_ids[product], "quantity": quantity})


@when(parsers.parse('I apply the coupon "{code}"'), target_fixture="cart")
def apply_coupon(page, code):
    return CartPage(page).open().apply_coupon(code)      # returned value becomes the "cart" fixture


@then(parsers.parse('the discount is "{amount}"'))
def discount_is(cart, amount):
    expect(cart.discount).to_have_text(amount)
```

| Piece | What it does |
| --- | --- |
| `scenarios("file.feature")` | creates one test per scenario (outline rows become parametrised tests) |
| `parsers.parse('... {quantity:d} "{product}"')` | takes values out of the step text; `:d` turns text into an int |
| `target_fixture="cart"` | what the step returns is available to later steps as the fixture `cart` |
| step arguments | any pytest fixture (`page`, `api`) plus the parsed values |
| `datatable` | a step's data table, as a list of rows |
| shared steps in `conftest.py` | steps used by several features ("I am logged in as a new customer") |
| tags | become pytest markers: `pytest -m smoke`, `pytest -m "cart and not smoke"` |

**Where the work happens.** Steps are thin: they call page objects (UI) or the API (set-up). Gherkin says **what**; the page object knows **how**. When a locator changes, you fix one page object, not fifty steps.

**Set-up through the API, the behaviour through the UI.** `Given my cart has 1 "Wireless Mouse"` calls the API (fast, reliable); `When I apply the coupon` uses the browser, because that is what the scenario is about (Day 36's API + UI idea).

## 5. The same thing in Cucumber and Behave

Your feature files do not change between tools; only the step code does.

| | pytest-bdd (Python) | Behave (Python) | Cucumber (Java) | Cucumber (JavaScript/TypeScript) |
| --- | --- | --- | --- | --- |
| Step | `@when(parsers.parse('I apply the coupon "{code}"'))` | `@when('I apply the coupon "{code}"')` | `@When("I apply the coupon {string}")` | `When('I apply the coupon {string}', async function (code) {...})` |
| Sharing state | fixtures, `target_fixture` | `context.cart = ...` | class fields / dependency injection (PicoContainer) | `this` (the World) |
| Hooks | pytest fixtures | `environment.py` (`before_scenario`) | `@Before`, `@After` | `Before`, `After` |
| Run by tag | `pytest -m smoke` | `behave --tags=smoke` | `-Dcucumber.filter.tags="@smoke"` | `--tags @smoke` |

## 6. Hands-on lab: ShopEasy in Gherkin (100 min)

The lab is in [industry-labs/m2-bdd-pytest-bdd](../../Real-Time-Project/industry-labs/m2-bdd-pytest-bdd/):

```
m2-bdd-pytest-bdd/
├── features/
│   ├── coupon.feature        # Background, Scenario, Scenario Outline + Examples, tags
│   ├── checkout.feature      # a data table, an outline over form fields
│   └── login.feature
├── tests/
│   ├── test_coupon.py        # scenarios("coupon.feature") + its When/Then steps
│   ├── test_checkout.py
│   └── test_login.py
├── conftest.py               # starts ShopEasy; shared Given steps; reuses the framework's page objects
└── pytest.ini                # bdd_features_base_dir = features; markers for the tags
```

### Step 1: read before you run (15 min)

Read the three feature files aloud to a partner as if they were the product owner. Could they spot a wrong rule? Then open `conftest.py` and find each shared `Given`.

### Step 2: run (10 min)

```bash
cd Real-Time-Project/industry-labs/m2-bdd-pytest-bdd
pip install -r requirements.txt
pytest -v                   # 14 passed
pytest -m smoke -v          # 3 passed, 11 deselected
```

Each scenario's title becomes the test name:

```
tests/test_coupon.py::test_a_small_first_order_gets_the_full_10 PASSED
tests/test_coupon.py::test_the_discount_is_10_but_never_more_than_rs_200[Wireless Mouse-2-- Rs 159.80-Rs 1,438.20] PASSED
```

### Step 3: break a step on purpose (10 min)

In `login.feature` change `Then they see the login error "..."` to `Then they see an error "..."` and run `pytest tests/test_login.py`:

```
pytest_bdd.exceptions.StepDefinitionNotFoundError: Step definition is not found: Then "they see an error "Email or password is incorrect."". Line 16 in scenario "A wrong password is refused" ...
```

Gherkin text must match a step exactly. Put it back. In a team, agree a small, shared step vocabulary and reuse it.

### Step 4: write your own (45 min)

Add `features/cart.feature` and `tests/test_cart.py` with:

1. "Quantity cannot be more than the stock": the Rain Jacket has 8 in stock; asking for 9 shows an error. (Use an `Examples` table with 7, 8 and 9 to test the boundary.)
2. "Express delivery adds Rs 149": one scenario, reusing the shared `Given` steps.
3. "Removing the last item shows the empty cart".

Reuse `CartPage` from the framework; add a step only when no existing step says the same thing.

### Step 5: bugs mode (10 min)

```bash
pytest --bugs-mode
```

Expected: 2 failed, 12 passed:

```
FAILED tests/test_checkout.py::test_cash_on_delivery_is_refused_from_rs_5000_reqchk02
FAILED tests/test_coupon.py::test_the_discount_is_10_but_never_more_than_rs_200[Mechanical Keyboard-1-- Rs 200.00-Rs 3,299.00]
```

The scenarios caught bug 1 (no Rs 200 cap) and bug 2 (cash on delivery over Rs 5,000). Notice how readable the failure is: a product owner can see which **rule** broke from the test name alone.

<details><summary>Answer for Step 4 (part 1)</summary>

```gherkin
@cart
Feature: Cart
  Background:
    Given I am logged in as a new customer

  Scenario Outline: Quantity cannot be more than the stock
    When I add <quantity> "Rain Jacket" to my cart
    Then the cart answer is <status>

    Examples:
      | quantity | status |
      | 7        | 201    |
      | 8        | 201    |
      | 9        | 409    |
```

```python
from pytest_bdd import parsers, scenarios, then, when

scenarios("cart.feature")


@when(parsers.parse('I add {quantity:d} "{product}" to my cart'), target_fixture="answer")
def add(api, customer, product_ids, quantity, product):
    return api.post("/api/cart/items", headers=customer["headers"],
                    data={"product_id": product_ids[product], "quantity": quantity})


@then(parsers.parse("the cart answer is {status:d}"))
def answer_is(answer, status):
    assert answer.status == status, answer.text()
```

This version checks the rule through the API: right when the rule lives in the back end. Add a UI version only if the page has its own logic to test (for example, the quantity list offering at most the stock).

</details>

## 7. Assignment (due before the next day)

1. Turn three of your Day 10 manual test cases into Gherkin scenarios, then review them with the checklist in section 3. Write what changed.
2. Add a `@regression` tag and make `pytest -m "regression and not smoke"` run the right set.
3. Run the scenarios in parallel with `pytest -n 4`. Why does it work without changes? (Hint: look at how each scenario gets its customer.)

## 8. Quiz

<details><summary>1. What is the "three amigos" meeting?</summary>

Business (product owner or analyst), development and testing meet before a story is built and agree on concrete examples of its behaviour. The examples become the scenarios.

</details>

<details><summary>2. What is the difference between Background and a Given step in a scenario?</summary>

Background steps run before every scenario in the feature; a Given in a scenario is only for that scenario. Put only set-up that every scenario needs in Background.

</details>

<details><summary>3. When do you use a Scenario Outline?</summary>

When the same behaviour must be checked with several sets of data, such as boundary values. Each Examples row becomes a separate test.

</details>

<details><summary>4. What does <code>target_fixture</code> do in pytest-bdd?</summary>

It makes the step's return value available as a fixture with that name, so later steps can use it (the `When` returns the cart page; the `Then` steps receive it as `cart`).

</details>

<details><summary>5. Why should a scenario not contain locators or URLs?</summary>

Scenarios describe behaviour for people. Locators and URLs are implementation details that change with redesigns; they belong in page objects, so one change is made in one place.

</details>

<details><summary>6. You see "StepDefinitionNotFoundError". What happened?</summary>

The step's text in the feature file does not match any step definition: a typo, a different word, or the step module was not imported (shared steps belong in conftest.py).

</details>

## 9. Interview questions with model answers

<details><summary>1. What is BDD, and how is it different from TDD?</summary>

TDD is a developer practice: write a failing unit test, make it pass, refactor. BDD widens this to behaviour the business cares about: the team agrees on examples in plain language (Gherkin) before building, and those examples become automated acceptance tests and living documentation. TDD is about code design; BDD is about shared understanding.

</details>

<details><summary>2. How do you keep a large BDD suite maintainable?</summary>

Declarative scenarios in business language; a small shared step vocabulary; thin steps that call page objects and API clients; set-up through the API; independent scenarios with their own data; tags for suites; and regular reviews that delete duplicate or imperative steps. Step definitions are code and get code review.

</details>

<details><summary>3. Your team writes Gherkin but no business person ever reads it. What do you suggest?</summary>

Either bring the business in (three amigos sessions, share the report with the product owner) or drop the Gherkin layer and write plain pytest tests with good names. Gherkin that only testers read costs maintenance and gives none of BDD's benefits.

</details>

<details><summary>4. How do you pass data between steps?</summary>

In pytest-bdd with fixtures and `target_fixture`; in Behave with the `context` object; in Cucumber with the World (JavaScript) or dependency injection (Java). Never with global variables, which break parallel runs.

</details>

<details><summary>5. How do you handle test data in BDD scenarios?</summary>

Each scenario creates what it needs in a `Given`, through the API or a builder, with unique values (a new customer per scenario). Examples tables hold the values that matter to the rule; everything else comes from sensible defaults in the step code.

</details>

## 10. Recap

1. BDD = agree on examples first; Gherkin is how you write them down.
2. Given (set-up), When (one action), Then (outcome); Background, Outline + Examples, tags, data tables.
3. Declarative, short, independent scenarios in business words.
4. pytest-bdd: `scenarios()`, `parsers.parse`, `target_fixture`; steps call page objects and the API.
5. The same feature files work with Behave and Cucumber; only the step code changes.
