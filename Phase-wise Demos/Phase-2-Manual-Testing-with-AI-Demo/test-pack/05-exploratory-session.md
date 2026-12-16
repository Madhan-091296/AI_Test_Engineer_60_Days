# 05 · Exploratory session report (Day 12)

> **Worked example.** Results below show what a good report looks like. Demo users on the live site change over time, so confirm every finding live before presenting it as fact.

**Charter:** Explore the cart and checkout **with** problem_user, error_user, rapid actions, the back button and two tabs **to discover** data and navigation bugs.

| Field | Value |
| --- | --- |
| Tester | (your name) |
| Duration | 45 minutes (demo: 20) |
| Heuristics used | SFDIPOT (Function, Data, Time), Interrupt, Goldilocks, Personas (hurried shopper) |
| AI help | Prompt P5 for 20 attack ideas; 8 used |

## Time split

Testing 70% · Bug investigation 20% · Setup 10%

## Test ideas tried

| Idea | Result |
| --- | --- |
| problem_user: add every product | Some buttons do not change to Remove → BUG |
| problem_user: checkout | Last name field does not keep text → BUG |
| error_user: Finish | Order does not complete → BUG (confirm on current site) |
| Add + remove the same item 10 times quickly | Badge stayed correct |
| Two tabs: remove in tab 1, checkout in tab 2 | Tab 2 still showed the item until refresh → question |
| Back button after Finish | Returned to overview; Finish again → "Thank you" again with empty cart → question |
| Open /checkout-step-two.html with an empty cart | Overview with $0.00 can be "finished" → question |
| 375 px wide window | Layout fine; menu usable |

## Bugs (one line each, details in 06)

- BUG-11 Last name not kept for problem_user (Critical)
- BUG-12 Some Add to cart buttons do nothing for problem_user (Major)
- BUG-13 Finish does not complete the order for error_user (Critical)

## Questions for the product owner

1. Should an order with an empty cart be possible?
2. Should another tab's cart update without refresh?

## Ideas for the next session

Sorting with problem_user; product detail pages; "Reset App State" in the menu.

> **AI write-up check:** the AI-generated version of this report added "payment failed" as a finding. That never happened (Sauce Demo has no payment step), so it was removed.
