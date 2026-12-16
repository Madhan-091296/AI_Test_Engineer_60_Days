# Day 20: Locators in Depth

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Most broken UI tests are broken locators. Today is a whole day on finding elements well: every Playwright locator, every option that matters (exact names, regular expressions, levels, states), how to narrow down with filters and chaining, how to work with lists, and how to read and fix the "strict mode violation" error. You finish by writing a **locator harness**: a script that proves each of your locators matches exactly what it should on ShopEasy.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 55 min | The locator family, `get_by_role` in depth, labels, placeholders, text, test ids, CSS and XPath, filters, chaining, positions, `and_`/`or_`, lists, strict mode, the locator picker |
| Hands-on lab | 95 min | A 35-locator harness on ShopEasy's login, product, checkout and help pages |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Use every `get_by_*` locator and its important options.
2. Narrow a locator down with `filter`, chaining and positions, and combine locators with `and_` and `or_`.
3. Work with lists of elements: count them, read them, loop over them.
4. Read a strict mode violation and fix it the right way.
5. Find and test locators quickly with the locator picker.

**Before you start.** Day 19 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A travel-booking team's suite breaks every sprint: designers move a button, a developer renames a CSS class, and 30 tests fail. A senior tester rewrites the locators to say what each element *is* ("the Book button in the Goa hotel's card") instead of where it sits ("the second button in the fourth div"). The next redesign breaks two tests instead of thirty.

## 1. The locator family

| Locator | Finds elements by... | ShopEasy example |
| --- | --- | --- |
| `get_by_role(role, name=...)` | Role and accessible name (Day 18) | `get_by_role("button", name="Log in")` |
| `get_by_label(text)` | The `<label>` of a form field | `get_by_label("Email")` |
| `get_by_placeholder(text)` | The grey hint text in a box | `get_by_placeholder("Search by name")` |
| `get_by_text(text)` | Visible text | `get_by_text("Your cart is empty.")` |
| `get_by_alt_text(text)` | An image's `alt` text | `get_by_alt_text("Profile photo of Asha Rao")` |
| `get_by_title(text)` | The `title` attribute | `get_by_title("Help assistant")` (the iframe) |
| `get_by_test_id(id)` | `data-testid` (or another attribute you choose) | `get_by_test_id("cart-badge")` |
| `locator("css")` / `locator("//xpath")` | CSS selector or XPath | `locator(".product-card")` |

Use them in that order of preference. Each one returns a **Locator**: a saved search, run again every time you use it.

## 2. `get_by_role` in depth

```python
page.get_by_role("button", name="Log in")                       # name CONTAINS "Log in", any upper/lower case
page.get_by_role("link", name="Register", exact=True)            # name is EXACTLY "Register"
page.get_by_role("heading", name=re.compile(r"^Order SE-\d+$"))  # a regular expression
page.get_by_role("heading", level=1)                             # the page's <h1>
page.get_by_role("radio", checked=True)                          # the selected radio button
page.get_by_role("button", name="Add to cart", disabled=True)    # only disabled ones
page.get_by_role("combobox", name="Sort by")                     # a <select>
page.get_by_role("searchbox", name="Search products")            # <input type="search">
```

Roles you will use most: `button`, `link`, `textbox`, `searchbox`, `checkbox`, `radio`, `combobox` (select), `option`, `heading`, `list`, `listitem`, `row`, `cell`, `dialog`, `img`, `navigation`, `main`, `alert`, `status`.

> ⚠️ **Name matching is a substring by default.** On the login page, `get_by_role("link", name="Log")` matches the "Log in" link. Use `exact=True` when one name is part of another.

## 3. Labels, placeholders, text and test ids

```python
page.get_by_label("Email")                       # <label for="email">Email</label><input id="email">
page.get_by_label("Bank", exact=True)            # NOT "Net banking": exact match only
page.get_by_placeholder("name@okbank")
page.get_by_text("Products")                     # contains "Products" (any case), ignores extra spaces
page.get_by_text("Products", exact=True)         # exactly "Products"
page.get_by_text(re.compile(r"\d+ products?"))   # "12 products" or "1 product"
page.get_by_test_id("product-card")              # data-testid="product-card"
```

`get_by_text` is for content (messages, headings, paragraphs). For something you click or type into, prefer `get_by_role` or `get_by_label`: they also check that the element is the right kind of thing.

**Test ids** are attributes developers add for tests, such as `data-testid="cart-badge"`. ShopEasy uses `data-testid`, Playwright's default. If an app uses another attribute (Sauce Demo uses `data-test`), set it once:

```python
playwright.selectors.set_test_id_attribute("data-test")
```

## 4. CSS and XPath through `locator()`

```python
page.locator("#email")                                  # CSS (the default)
page.locator("button.primary")
page.locator("//h2[text()='Wireless Mouse']")           # XPath: starts with // (or "xpath=...")
page.locator("[data-testid='product-card']").locator("button")   # CSS inside CSS
```

Use them when no user-facing locator fits, for example a structural element with no role or text.

## 5. Narrowing down: filter, chaining and positions

![Locator preference ladder](../images/d18-locator-ladder.svg)

> 💡 **In plain words:** narrowing down is like finding a friend in a stadium: first the right stand (the product card for "Clean Code"), then the right row (its button). Never "seat 4,512" (a position), because seats get renumbered.

```python
cards = page.get_by_test_id("product-card")

cards.filter(has_text="Clean Code")                                   # cards containing this text
cards.filter(has_not_text="In stock")                                 # cards NOT containing it
cards.filter(has=page.get_by_role("heading", name="Clean Code", exact=True))   # containing this element
cards.filter(has_not=page.get_by_text("Final Sale"))                  # NOT containing this element
cards.filter(visible=True)                                            # only visible ones

# chaining: search INSIDE another locator
cards.filter(has_text="Desk Lamp").get_by_role("button", name="Add to cart").click()

# positions: when the position IS what you test ("the first result")
cards.first; cards.last; cards.nth(2)                                 # nth starts at 0
```

> ⚠️ `has_text="Mug"` matches any card containing "Mug" anywhere, also in a description. For an exact product, filter with `has=get_by_role("heading", name=..., exact=True)`: the framework in the real-time project does this.

### Combining locators: `and_` and `or_`

```python
# both conditions on the SAME element: Add to cart buttons that are enabled
page.get_by_role("button", name="Add to cart").and_(page.locator(":enabled"))

# either one: the cart link when logged in, the login link when not
page.get_by_test_id("cart-link").or_(page.get_by_role("link", name="Log in"))
```

## 6. Lists of elements

```python
names = page.get_by_test_id("product-name")
names.count()                         # how many right now (does NOT wait)
names.all_inner_texts()               # ['Ceramic Coffee Mug', 'Clean Code', ...]
for card in page.get_by_test_id("product-card").all():   # a list of locators, one per element
    print(card.get_by_test_id("product-price").inner_text())

expect(names).to_have_count(8)                                   # waits until there are 8
expect(names.first).to_have_text("Ceramic Coffee Mug")
expect(page.get_by_test_id("cart-row")).to_have_text([re.compile("Clean Code"), re.compile("Wireless Mouse")])  # every row, in order (the cart sorts by name)
```

> ⚠️ `count()`, `all()` and `all_inner_texts()` read **now**. On a page that draws its content after an API call (ShopEasy's product list and cart), wait first with an `expect`, or you may count 0. Day 21 explains why.

## 7. Strict mode: one element per action

An action (`click`, `fill`, `check`...) or a single-element assertion needs exactly **one** match. Otherwise:

```
Error: strict mode violation: get_by_label("UPI") resolved to 2 elements:
    1) <input type="radio" value="upi" ...> aka get_by_role("radio", name="UPI")
    2) <input id="upi_id" ...> aka get_by_role("textbox", name="UPI ID")
```

This is a real error from building the ShopEasy framework: the label "UPI ID" contains "UPI". Read the list: Playwright even suggests unique locators ("aka ..."). Fixes, best first:

| Fix | Example |
| --- | --- |
| Say what kind of element | `get_by_role("radio", name="UPI")` |
| Match exactly | `get_by_label("Bank", exact=True)` (not "Net banking") |
| Scope to a parent | `cards.filter(has_text="Desk Lamp").get_by_role("button")` |
| Choose a position on purpose | `cards.first` (only when the position is what you test) |

> ⚠️ A strict mode violation can also be a **real bug**: in the real-time project, two copies of the same product card appeared after a fast search, and strict mode caught it ([BUG-003](../../Real-Time-Project/docs/bug-reports.md)). Read the error before "fixing" the locator.

## 8. Finding locators fast: the locator picker

```bash
playwright codegen http://127.0.0.1:8000/products
```

In the Inspector window, click **Pick locator** and hover over any element: it shows the locator Playwright recommends. Click to copy it. You can also type a locator into the box and see what it highlights on the page. In a running test, `page.pause()` opens the same Inspector at that line.

## 9. Locators that break

| Fragile | Why it breaks | Better |
| --- | --- | --- |
| `locator("div > div:nth-child(3) > button")` | Any layout change | `get_by_role("button", name="Checkout")` |
| `locator("#input-7f3a9")` | Generated ids change every build | `get_by_label("Email")` |
| `locator(".css-1x2y3z")` | Generated class names | A role, label or test id |
| `cards.nth(6)` for "the headphones card" | New products change positions | `cards.filter(has=heading "Noise Cancelling Headphones")` |
| `get_by_text("Submit")` for a button | Also matches other text with "Submit" | `get_by_role("button", name="Submit")` |
| A long absolute XPath | Every change in the tree | Anything above |

## 10. Hands-on lab: a locator harness (95 min)

Instead of checking locators one by one in DevTools, write a script that checks them all and reports PASS or FAIL: re-run it after every change to the app. Start ShopEasy fresh (`python -m shopeasy_app --reset`).

### Part A: Write your own (60 min)

For each description, write a locator and the number of elements it must match, then check it with this helper:

```python
def check(page, description, locator, expected):
    count = locator.count()
    status = "PASS" if count == expected else "FAIL"
    print(f"{status}  {description:<55} expected {expected}, found {count}")
    return status == "PASS"
```

| Page | Find... | Expected |
| --- | --- | --- |
| /login | The Email box, the Password box, the Log in button | 1 each |
| /login | The `<h1>` | 1 |
| /login | The Register link (exact name) | 1 |
| /products (after login), page 1 | All product cards; all Add to cart buttons | 8; 8 |
| page 1 | The Clean Code card (by its heading, exactly) | 1 |
| page 1 | The Add to cart button inside the Desk Lamp card | 1 |
| page 1 | Headings matching "mug" or "lamp" in any case | 2 |
| page 1 | The search box (role), the sort dropdown (role), the search box (placeholder) | 1 each |
| page 2 (click Next) | Cards without "In stock"; cards marked Final Sale | 2; 1 |
| page 2 | Enabled Add to cart buttons; disabled ones | 3; 1 |
| /checkout (with something in the cart) | The UPI radio button; all payment radios; the checked radio | 1; 4; 1 |
| /checkout | `get_by_label("UPI")` and `get_by_label("Bank")`: the strict mode traps | 2 each |
| /help | The question box inside the help assistant iframe | 1 |

### Part B: Compare with the answer (25 min)

<details><summary>Answer: the complete harness (35 locators, all PASS on a fresh ShopEasy)</summary>

```python
"""Day 20 lab answer: every locator with the number of elements it must match on ShopEasy."""
import re

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8000"


def check(page, description, locator, expected):
    count = locator.count()
    status = "PASS" if count == expected else "FAIL"
    print(f"{status}  {description:<55} expected {expected}, found {count}")
    return status == "PASS"


with sync_playwright() as p:
    api = p.request.new_context(base_url=BASE)
    try:
        api.get("/api/health")                         # fail early with a clear message
    except Exception:
        raise SystemExit("ShopEasy is not running: start it with python -m shopeasy_app --reset")
    api.post("/api/test/reset")                        # fresh seed data: the run must not depend on earlier runs
    api.dispose()
    browser = p.chromium.launch()
    page = browser.new_page()
    results = []

    page.goto(f"{BASE}/login")
    results += [
        check(page, "Email box by label", page.get_by_label("Email"), 1),
        check(page, "Password box by label", page.get_by_label("Password"), 1),
        check(page, "Log in button by role", page.get_by_role("button", name="Log in"), 1),
        check(page, "link whose name CONTAINS 'Log' (substring match)", page.get_by_role("link", name="Log"), 1),
        check(page, "heading level 1", page.get_by_role("heading", level=1), 1),
        check(page, "Practice accounts summary by text", page.get_by_text("Practice accounts"), 1),
        check(page, "Register link by exact name", page.get_by_role("link", name="Register", exact=True), 1),
    ]
    page.get_by_label("Email").fill("asha@shopeasy.test")
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("product-card")).to_have_count(8)

    cards = page.get_by_test_id("product-card")
    # page 1 of the list (sorted by name): Ceramic Coffee Mug ... Rain Jacket
    results += [
        check(page, "all product cards", cards, 8),
        check(page, "all 'Add to cart' buttons", page.get_by_role("button", name="Add to cart"), 8),
        check(page, "card filtered by text", cards.filter(has_text="Clean Code"), 1),
        check(page, "card filtered by its heading (has=)", cards.filter(has=page.get_by_role("heading", name="Clean Code", exact=True)), 1),
        check(page, "button inside one card (chaining)", cards.filter(has_text="Desk Lamp").get_by_role("button"), 1),
        check(page, "first card (.first)", cards.first, 1),
        check(page, "third card (.nth(2))", cards.nth(2), 1),
        check(page, "product names by test id", page.get_by_test_id("product-name"), 8),
        check(page, "headings matching mug or lamp (regex, any case)", page.get_by_role("heading", name=re.compile("mug|lamp", re.I)), 2),
        check(page, "search box by role", page.get_by_role("searchbox", name="Search products"), 1),
        check(page, "sort dropdown by role combobox", page.get_by_role("combobox", name="Sort by"), 1),
        check(page, "search box by placeholder", page.get_by_placeholder("Search by name"), 1),
        check(page, "cart link OR login link (or_)", page.get_by_test_id("cart-link").or_(page.get_by_role("link", name="Log in")), 1),
        check(page, "CSS: cards via class", page.locator(".product-card"), 8),
    ]
    page.get_by_role("button", name="Next").click()
    expect(page.get_by_test_id("page-info")).to_have_text("Page 2 of 2")
    # page 2: Steel Water Bottle, The Pragmatic Programmer, USB-C Charger 65W, Wireless Mouse
    results += [
        check(page, "cards on page 2", cards, 4),
        check(page, "cards WITHOUT 'In stock' (has_not_text)", cards.filter(has_not_text="In stock"), 2),
        check(page, "cards marked Final Sale", cards.filter(has_text="Final Sale"), 1),
        check(page, "enabled Add to cart buttons (and_)", page.get_by_role("button", name="Add to cart").and_(page.locator(":enabled")), 3),
        check(page, "disabled Add to cart buttons", page.get_by_role("button", name="Add to cart", disabled=True), 1),
        check(page, "XPath: add button in Wireless Mouse card", page.locator("//h2[text()='Wireless Mouse']/ancestor::li//button"), 1),
    ]
    print(cards.filter(has_not_text="In stock").get_by_test_id("product-name").all_inner_texts())
    page.goto(f"{BASE}/checkout")  # redirects to /cart (empty cart)
    # count() does NOT wait: the cart is drawn after an API call, so wait for it first
    expect(page.get_by_test_id("cart-empty")).to_be_visible()
    results.append(check(page, "empty cart message by text", page.get_by_text("Your cart is empty."), 1))
    page.goto(f"{BASE}/products/1")
    page.get_by_role("button", name="Add to cart").click()
    expect(page.get_by_test_id("cart-badge")).to_have_text("1")
    page.goto(f"{BASE}/checkout")
    results += [
        check(page, "UPI radio by role", page.get_by_role("radio", name="UPI"), 1),
        check(page, "get_by_label('UPI'): strict-mode trap", page.get_by_label("UPI"), 2),
        check(page, "get_by_label('Bank'): trap with Net banking", page.get_by_label("Bank"), 2),
        check(page, "get_by_label('Bank', exact=True)", page.get_by_label("Bank", exact=True), 1),
        check(page, "all radio buttons for payment", page.get_by_role("radio"), 4),
        check(page, "checked radio (checked=True)", page.get_by_role("radio", checked=True), 1),
    ]
    page.goto(f"{BASE}/help")
    frame = page.frame_locator("iframe[title='Help assistant']")
    results.append(check(page, "box inside the help iframe", frame.get_by_label("Your question"), 1))
    print(f"\n{sum(results)} of {len(results)} locators PASS")
    browser.close()
```

</details>

Notice three things in the answer: it **resets the data first** (otherwise Asha's cart keeps items from the last run, and the "empty cart" check fails the second time); it **waits with `expect` before counting** the cart message (the cart is drawn after an API call); and the **page 1 / page 2 split** (Wireless Mouse and the out-of-stock charger are on page 2, so a locator for them finds 0 on page 1). All three happened while this lab was written.

### Part C: Break the app (10 min)

In DevTools, change the text of the "Log in" button to "Sign in" and the class of one product card. Which of your locators would now fail? Which kind of locator survived both changes?

## 11. Assignment (due before Day 21)

1. Extend your harness with 10 locators for the cart page (rows, quantity boxes, remove buttons, coupon box, delivery options, total) and the order page.
2. For each strict mode trap you hit, write the error and the fix you chose.
3. Ask AI to suggest locators for the checkout form from its HTML. Add them to the harness: how many PASS?

## 12. Quiz

<details><summary>1. What is the default name matching of `get_by_role`, and how do you change it?</summary>

A case-insensitive substring. Use `exact=True` for an exact match, or a regular expression for a pattern.

</details>

<details><summary>2. How do you find the Add to cart button of one product card?</summary>

Filter the cards, then chain: `cards.filter(has=page.get_by_role("heading", name="Desk Lamp", exact=True)).get_by_role("button", name="Add to cart")`.

</details>

<details><summary>3. What is the difference between `filter(has_text=...)` and `filter(has=...)`?</summary>

`has_text` keeps elements whose text contains the string anywhere; `has` keeps elements that contain an element matching another locator, which can be exact.

</details>

<details><summary>4. Why can `count()` return 0 on a page that clearly shows the elements?</summary>

It reads the page immediately; content drawn after an API call may not be there yet. Wait with `expect(...).to_have_count(...)` or `to_be_visible()` first.

</details>

<details><summary>5. `get_by_label("UPI")` matches 2 elements. Give two fixes.</summary>

`get_by_role("radio", name="UPI")`, or `get_by_label("UPI", exact=True)`.

</details>

<details><summary>6. When is `nth()` acceptable?</summary>

When the position itself is what you test, such as "the first search result is the cheapest". Not to point at a particular product.

</details>

<details><summary>7. What does `and_` do?</summary>

Keeps elements that match both locators, such as Add to cart buttons that are also enabled.

</details>

<details><summary>8. How do you see the locator Playwright would choose for an element?</summary>

`playwright codegen <url>` (or `page.pause()`), then Pick locator and hover over the element.

</details>

## 13. Interview questions with model answers

<details><summary>1. What is a strict mode violation and how do you handle it?</summary>

An action's locator matched more than one element, so Playwright refuses to guess. I read the matched elements in the error, then make the locator unique by role, exact name or scoping to a parent; I choose a position only when position is the point. I also check whether two matches are a real bug, such as duplicated content.

</details>

<details><summary>2. How do you write locators that survive redesigns?</summary>

Describe what an element is to the user: role and accessible name, label, visible text; scope to meaningful parents (the card for this product); use test ids where text is not stable; avoid positions, generated ids and classes, and long CSS or XPath paths. Keep locators in page objects so a change is fixed in one place.

</details>

<details><summary>3. How do you verify a list on the page, for example sorted prices?</summary>

Wait for the list with `expect(...).to_have_count(n)`, read it with `all_inner_texts()`, convert to numbers, and compare with `sorted()`; or check the exact list with `expect(locator).to_have_text([...])`.

</details>

## 14. Recap

1. Prefer `get_by_role`, `get_by_label`, `get_by_placeholder`, `get_by_text`, `get_by_test_id`; CSS and XPath last.
2. Names match as substrings by default: use `exact=True` or a regular expression when needed.
3. Narrow down with `filter` and chaining; use positions only when position is the point.
4. Lists: `count()` and `all()` read now; `expect` waits.
5. Strict mode errors list the matches: fix the locator, or report the bug they reveal.
