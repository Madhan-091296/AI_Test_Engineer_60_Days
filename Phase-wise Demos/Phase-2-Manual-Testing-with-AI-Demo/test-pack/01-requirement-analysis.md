# 01 · Requirement analysis (Day 8)

## The vague requirement

> Shoppers can check out their cart. They enter their details and see a summary before confirming. Tax is added. After confirming, they see a thank-you message. They can cancel at any time. The checkout should be quick and easy to use.

## Explicit rules

1. Shoppers can check out their cart.
2. They enter details before a summary.
3. The summary is shown before confirming.
4. Tax is added.
5. A thank-you message follows confirmation.
6. Cancel is possible at any time.

## Ambiguities (quoted) and missing information

| Quote | Pattern | Question |
| --- | --- | --- |
| "their details" | Undefined fields | Which fields? Which are required? Any format rules? |
| "Tax is added" | Undefined limits | What rate? On which amount? Rounding? |
| "a summary" | Undefined content | What does it show: items, item total, tax, total, shipping? |
| "cancel at any time" | Missing states | Cancel from where to where? Is the cart kept? |
| "quick" | Vague adjective | Target time per page? |
| "easy to use" | Vague adjective | Any accessibility standard (WCAG AA)? |
| (silent) | Missing error behaviour | What messages for missing or invalid details? |
| (silent) | Missing states | What happens to the cart after confirming? Can an empty cart be checked out? |
| (silent) | Missing roles | Guest checkout or logged-in only? |

## What the AI invented (removed in review)

- "Postal code must be 6 digits": not in the requirement. → Turned into question Q4.
- "Payment by card or UPI": Sauce Demo has no payment step. → Removed.
- "An order confirmation email is sent": not stated. → Turned into question Q9.

## Final question list for the product owner (blockers marked ★)

| # | Topic | Question |
| --- | --- | --- |
| Q1 ★ | Details | Which fields are required at checkout? |
| Q2 ★ | Tax | What is the tax rate and how is it rounded? |
| Q3 ★ | Summary | What exactly does the summary show? |
| Q4 | Details | Are there format rules for the postal code? |
| Q5 ★ | Cancel | Where does cancel go from each step, and is the cart kept? |
| Q6 | Errors | What are the exact error messages? |
| Q7 ★ | Cart | Is the cart emptied after the order? Can an empty cart be checked out? |
| Q8 | Speed | What is the response time target? |
| Q9 | Email | Is any confirmation sent? |
| Q10 | Accessibility | Is WCAG 2.1 AA required? |

**Answers received (used in the rest of the pack):** first name, last name and postal code required, no format rules (Q1, Q4); tax 8%, rounded to cents (Q2); summary shows items, item total, tax, total (Q3); cancel on information returns to cart, cancel on overview returns to products, cart kept (Q5); messages as on the live site (Q6); cart emptied after order (Q7); others out of scope for 3.2.
