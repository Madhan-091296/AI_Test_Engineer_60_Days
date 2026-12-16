# 04 · Bug reports, life cycle and user stories (Day 4)

## A bad report and the fixed version

**Bad:**

> cart broken!!! please fix asap. problem user

**Fixed:**

| Field | Value |
| --- | --- |
| ID | BUG-01 |
| Title | Add to cart does not work for "Sauce Labs Bolt T-Shirt" when logged in as problem_user |
| Environment | https://www.saucedemo.com, Chrome (latest), Windows 11 |
| Preconditions | Logged in as problem_user, cart empty |
| Steps | 1. On the inventory page, click "Add to cart" on Sauce Labs Bolt T-Shirt. 2. Look at the button and the cart badge. |
| Expected | Button changes to "Remove"; badge shows 1 |
| Actual | Nothing changes; badge not shown |
| Reproducibility | 5/5 |
| Severity / Priority | Major / P2: a core flow fails for some products; other products work (workaround) |
| Attachments | screenshot-bug01.png |

## More real bugs (problem_user, error_user)

Behaviour of these demo users can change over time: confirm on the site before class.

| ID | Title | Severity | Priority | Why |
| --- | --- | --- | --- | --- |
| BUG-02 | All product images show the same dog picture for problem_user | Minor | P2 | Cosmetic but very visible to every customer |
| BUG-03 | Sorting by price or name has no effect for problem_user | Major | P3 | Feature broken; workaround: browse manually |
| BUG-04 | Last name field cannot be typed into on checkout for problem_user | Critical | P1 | Checkout cannot be completed |
| BUG-05 | "Finish" does not complete the order for error_user | Critical | P1 | No order can be placed |

## Life cycle of BUG-04

```
New (tester) → Assigned (lead → dev) → Open → Fixed → Ready for retest (build 2.4.1)
→ Retest: last name now accepts text, order completes → Verified → Closed
If the fix failed: Reopened → Assigned
```

## User story with acceptance criteria (Gherkin)

> As a **shopper**, I want to **check out my cart**, so that **I can buy the items I chose**.

```gherkin
Scenario: Successful checkout
  Given I am logged in as standard_user
  And "Sauce Labs Backpack" is in my cart
  When I check out with first name "Asha", last name "Rao" and postal code "560001"
  And I click Finish
  Then I see "Thank you for your order!"
  And my cart is empty

Scenario: Postal code is required
  Given I am on the checkout information page
  When I leave the postal code empty and click Continue
  Then I see the error "Error: Postal Code is required"
  And I stay on the checkout information page

Scenario: Totals are correct
  Given "Sauce Labs Backpack" ($29.99) is my only cart item
  When I reach the checkout overview
  Then the item total is "$29.99", the tax is "$2.40" and the total is "$32.39"
```

INVEST check: Independent ✓, Negotiable ✓, Valuable ✓, Estimable ✓, Small ✓, Testable ✓ (every criterion is observable).

## Where the tester fits in this sprint

| Event | Tester did |
| --- | --- |
| Refinement | Asked about postal code rules and coupon behaviour |
| Planning | Estimated 1 day of testing for checkout |
| Daily stand-up | "Tested checkout for standard_user; raised BUG-04; blocked on error_user build" |
| Review | Demoed checkout with the product owner |
| Retrospective | Proposed adding data-test attributes to all buttons |
