# Day 39: Accessibility Testing

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

About one in six people has a disability, and accessibility is a legal requirement in many countries. Today you learn the WCAG standard and its POUR principles, then automate what can be automated on ShopEasy: axe-core scans, keyboard-only journeys, focus order, ARIA snapshots of what a screen reader announces, and error messages that are announced. You also learn what automation cannot check.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | WCAG and POUR, automated scans, keyboard testing, focus, roles and names, ARIA snapshots, live regions, manual checks |
| Hands-on lab | 105 min | Twelve accessibility tests on ShopEasy, and a deliberately broken page |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain WCAG, its levels and the POUR principles.
2. Run axe-core scans with Playwright and gate a build on WCAG A/AA rules.
3. Test keyboard-only journeys and focus order.
4. Check what a screen reader announces with ARIA snapshots and live regions.
5. Explain which accessibility checks still need a person.

**Before you start.** Day 38 done. `pip install axe-playwright-python`. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A government services portal is sued because blind citizens cannot complete its forms: the fields have no labels and the error messages are never announced. The fix takes a week; finding the problems took one axe scan and ten minutes with the keyboard. The portal now runs accessibility checks on every build.

## 1. Accessibility (a11y)

![POUR principles](../images/d31-pour.svg)

> 💡 **In plain words:** accessibility means everyone can use the product, including people who are blind, deaf, colour-blind or cannot use a mouse, the way ramps and lifts make a building usable by everyone.

About one in six people has a disability. Accessibility is also a legal requirement in many countries and for government sites (in India, the GIGW guidelines and the Rights of Persons with Disabilities Act).

**WCAG (Web Content Accessibility Guidelines)** is the standard. Version 2.1 or 2.2, level **AA** is the usual target. Four principles, **POUR**:

| Principle | Meaning | Examples |
| --- | --- | --- |
| Perceivable | Users can perceive the content | Alt text on images; enough colour contrast (4.5:1 for normal text); captions |
| Operable | Users can operate it | Everything works with the keyboard; visible focus; no keyboard traps; enough time |
| Understandable | Users can understand it | Labels on form fields; clear error messages; predictable navigation |
| Robust | Works with assistive technology | Valid HTML; correct roles and names for custom controls |

**Testing approach:**

- **Automated scan** (axe-core, Lighthouse, WAVE): finds about a third of issues (missing alt text, contrast, missing labels).
- **Keyboard test:** Tab through the whole page. Can you reach and use everything? Is focus visible?
- **Screen reader test:** NVDA (Windows, free), VoiceOver (Mac/iPhone), TalkBack (Android).
- **Zoom to 200%:** content still usable?

## 2. Automating accessibility checks

### Scans with axe-core

**axe-core** is the most used accessibility rules engine; `axe-playwright-python` runs it on a Playwright page. Fail the build on WCAG A/AA rules:

```python
from axe_playwright_python.sync_playwright import Axe

WCAG = {"wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"}

def wcag_violations(page) -> list[str]:
    results = Axe().run(page).response["violations"]
    return [f"{v['id']}: {len(v['nodes'])} element(s)" for v in results if WCAG & set(v["tags"])]
```

ShopEasy was built accessible: its pages have **no** WCAG A/AA violations. To prove a scan can fail, break a page on purpose (remove the Email label) and scan again: axe reports `label`. On a site that was not built carefully, scans find real problems (the Phase 5 demo shows Sauce Demo's).

### The keyboard

Everything must work without a mouse: `Tab` moves forward, `Shift+Tab` back, `Enter` activates, arrows move inside a group of radio buttons, `Escape` closes a dialog. Check that focus goes where expected with `to_be_focused()`, and that a **skip link** lets keyboard users jump past the menu.

### What a screen reader announces

- **Roles and names:** every `get_by_role(..., name=...)` locator in your suite is a small accessibility check.
- **ARIA snapshots:** `to_match_aria_snapshot` compares the accessibility tree (roles, names, states such as `[checked]`) with what you expect. Get the current tree with `print(locator.aria_snapshot())`, review it, and paste it into the test.
- **Live regions:** error messages with `role="alert"` (and status messages with `role="status"`) are announced as soon as they appear. ShopEasy's login error is one.

### What still needs a person

Automated scans find only part of the problems (often estimated at about a third). Keep manual checks for key journeys: a screen reader (NVDA on Windows, VoiceOver on Mac and iPhone, TalkBack on Android), zoom to 200%, colour contrast in context, and whether text and labels make sense.

## 3. Hands-on lab (105 min)

Write these tests on ShopEasy, then compare with [course-labs/day39-accessibility](../../Real-Time-Project/course-labs/day39-accessibility/) (expected: 12 passed):

1. Scan six public pages for WCAG A/AA violations (and wait for the product list before scanning /products).
2. Scan the cart and checkout as a logged-in customer.
3. Remove the Email label with `page.evaluate` and prove the scan catches it.
4. The first `Tab` on /products focuses "Skip to content".
5. Search with the keyboard only (type, Enter).
6. The checkout's Payment group, as a screen reader hears it (ARIA snapshot).
7. A wrong password's error is announced (`role="alert"`).

<details><summary>Answer: the twelve tests</summary>

```python
"""Day 39: accessibility on ShopEasy: axe-core scans, a keyboard-only checkout, ARIA snapshots, focus."""
import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

WCAG = {"wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"}


def wcag_violations(page: Page) -> list[str]:
    results = Axe().run(page).response["violations"]
    return [f"{v['id']}: {len(v['nodes'])} element(s)" for v in results if WCAG & set(v["tags"])]


@pytest.mark.parametrize("path", ["/login", "/register", "/products", "/products/1", "/help", "/terms"])
def test_public_pages_meet_wcag_aa(page: Page, path):
    page.goto(path)
    if path == "/products":
        expect(page.get_by_test_id("product-card")).to_have_count(8)
    assert wcag_violations(page) == []


def test_cart_and_checkout_meet_wcag_aa(customer_page: Page):
    customer_page.request.post("/api/cart/items", data={"product_id": 1, "quantity": 1})
    for path in ["/cart", "/checkout"]:
        customer_page.goto(path)
        expect(customer_page.get_by_role("heading", level=1)).to_be_visible()
        assert wcag_violations(customer_page) == [], path


def test_a_broken_page_is_caught(page: Page):
    """Prove the scan works: remove the Email label and scan again."""
    page.goto("/login")
    page.evaluate("document.querySelector('label[for=email]').remove()")
    assert any(v.startswith("label") for v in wcag_violations(page))


def test_skip_link_is_the_first_tab_stop(page: Page):
    page.goto("/products")
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()


def test_search_with_the_keyboard_only(page: Page):
    page.goto("/products")
    page.get_by_label("Search products").focus()
    page.keyboard.type("lamp")
    page.keyboard.press("Enter")                       # submits the search form
    expect(page.get_by_test_id("product-name")).to_have_text(["Desk Lamp"])


def test_checkout_form_as_a_screen_reader_hears_it(customer_page: Page):
    customer_page.request.post("/api/cart/items", data={"product_id": 1, "quantity": 1})
    customer_page.goto("/checkout")
    expect(customer_page.get_by_role("group", name="Payment")).to_match_aria_snapshot("""
        - group "Payment":
          - radio "UPI" [checked]
          - radio "Credit or debit card"
          - radio "Net banking"
          - radio "Cash on delivery"
    """)


def test_errors_are_announced(page: Page):
    """Error messages use role="alert", so screen readers announce them at once."""
    page.goto("/login")
    page.get_by_label("Email").fill("nobody@shopeasy.test")       # unknown email: same message, and no real
                                                                  # account collects failed logins (5 lock it)
    page.get_by_label("Password").fill("wrong")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_role("alert")).to_have_text("Email or password is incorrect.")
```

</details>

Then try it yourself: turn on NVDA (Windows) or VoiceOver (Mac), close your eyes, and log in to ShopEasy. What was hard?

## 4. Assignment (due before Day 40)

1. Add a keyboard-only checkout: fill the address with Tab and typing, choose a payment radio with the arrow keys, and place the order with Enter.
2. Scan the admin page as the admin, and the order page after an order. Report anything axe finds.
3. Write a one-page accessibility test plan for ShopEasy: what is automated, what is manual, how often.

## 5. Quiz

<details><summary>1. What does POUR stand for?</summary>

Perceivable, Operable, Understandable, Robust.

</details>

<details><summary>2. What share of accessibility issues do automated scanners find?</summary>

Only some, often estimated at about a third; keyboard and screen reader testing are still needed.

</details>

<details><summary>3. How do you prove an accessibility scan can fail?</summary>

Break the page on purpose (for example remove a label with `page.evaluate`) and check the scan reports the matching rule.

</details>

<details><summary>4. What does `role="alert"` do?</summary>

Screen readers announce the element's text as soon as it appears, so users hear error messages without looking for them.

</details>

<details><summary>5. What is a skip link, and how do you test it?</summary>

A link at the very start of the page that jumps past the menu to the main content. Press Tab once and check it is focused, then Enter and check the focus moved to the main content.

</details>

## 6. Interview questions with model answers

<details><summary>1. How do you test accessibility?</summary>

Automated axe-core scans in the pipeline gated on WCAG A/AA, keyboard-only journeys, ARIA snapshots of key forms, and role-based locators throughout the suite; plus manual checks with NVDA or VoiceOver, 200% zoom and colour contrast, against WCAG 2.1 or 2.2 AA.

</details>

## 7. Recap

1. WCAG 2.2 AA is the usual target; POUR: perceivable, operable, understandable, robust.
2. axe-core scans gate the build on WCAG A/AA rules; prove the scan can fail.
3. Keyboard journeys and focus order are easy to automate.
4. ARIA snapshots and live regions check what a screen reader announces.
5. Automation finds part of the problems; keep manual screen-reader checks.
