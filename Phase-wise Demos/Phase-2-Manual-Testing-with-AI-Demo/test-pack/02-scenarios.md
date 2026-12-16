# 02 · Test scenarios after pruning (Day 9)

AI produced 34 scenarios. Review result: 21 kept, 5 merged (duplicates), 4 removed as out of scope (payment methods, email, guest checkout, coupons), 2 removed as invented rules, 2 rewritten (too vague). 6 added by the tester.

| ID | Scenario | Covers | Source |
| --- | --- | --- | --- |
| S01 | Verify checkout completes with valid details for one item | AC1, AC3 | AI |
| S02 | Verify checkout completes with several items | AC1, AC3 | AI |
| S03 | Verify the overview lists every cart item | AC2 | AI |
| S04 | Verify the item total equals the sum of item prices | AC2 | AI |
| S05 | Verify tax is 8% of the item total, rounded to cents | AC2 | AI (edited) |
| S06 | Verify total = item total + tax | AC2 | AI |
| S07 | Verify "Thank you for your order!" after Finish | AC3 | AI |
| S08 | Verify the cart is empty after the order | AC5 | AI |
| S09 | Verify first name is required | AC1 | AI |
| S10 | Verify last name is required | AC1 | AI |
| S11 | Verify postal code is required | AC1 | AI |
| S12 | Verify the error when all fields are empty (which shows first?) | AC1 | Tester |
| S13 | Verify fields with only spaces | AC1 | AI |
| S14 | Verify very long values (200 characters) | Risk | AI |
| S15 | Verify names with apostrophes, hyphens and non-Latin letters | Risk | Tester |
| S16 | Verify script text in a field is not executed | Risk | Tester |
| S17 | Verify Cancel on information returns to the cart with items kept | AC4 | AI |
| S18 | Verify Cancel on overview returns to the product list | AC4 | AI |
| S19 | Verify Back button after Finish does not re-place the order | Risk | Tester |
| S20 | Verify refresh on the overview keeps correct totals | Risk | AI |
| S21 | Verify checkout overview cannot be opened directly with an empty cart | Risk | Tester |
| S22 | Verify a double-click on Finish places one order | Risk | AI |
| S23 | Verify checkout works for problem_user | Risk | AI |
| S24 | Verify checkout works for error_user | Risk | Tester |
| S25 | Verify each checkout page loads in under 2 seconds | Non-functional | AI (rewritten) |
| S26 | Verify checkout is usable with the keyboard only | Non-functional | AI |
| S27 | Verify checkout on a 375 px wide phone screen | Non-functional | AI |

## Coverage matrix

| AC | Positive | Negative | Edge |
| --- | --- | --- | --- |
| AC1 | S01, S02 | S09-S13 | S14, S15, S16 |
| AC2 | S03-S06 | — | S20 |
| AC3 | S07 | — | S19, S22 |
| AC4 | S17, S18 | — | — |
| AC5 | S08 | S21 | — |

Gap: AC2 has no negative scenario. There is no user input on the overview, so none is possible: recorded as reviewed.
