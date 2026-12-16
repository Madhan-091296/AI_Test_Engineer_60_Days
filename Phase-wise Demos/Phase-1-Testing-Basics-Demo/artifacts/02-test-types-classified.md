# 02 · Test types and levels, classified (Day 2)

| # | Scenario on Sauce Demo | Level | Functional? | Type |
| --- | --- | --- | --- | --- |
| 1 | A developer tests the function that adds 8% tax | Unit | Functional | White-box |
| 2 | New build: login, product list, cart and checkout all open | System | Functional | Smoke |
| 3 | The cart page shows the items saved by the product page | Integration | Functional | Integration |
| 4 | Full purchase: login → add 2 items → checkout → finish | System | Functional | End-to-end |
| 5 | Re-run the steps of bug BUG-03 (wrong badge) after the fix | System | Functional | Retesting |
| 6 | Re-run all cart and checkout tests after the badge fix | System | Functional | Regression |
| 7 | After the badge fix, test the cart area in depth for 20 minutes | System | Functional | Sanity |
| 8 | Postal code "abc!!" is rejected with a message | System | Functional | Negative |
| 9 | Inventory page loads in under 2 seconds for `performance_glitch_user` | System | Non-functional | Performance |
| 10 | Open `/inventory.html` after logout | System | Non-functional | Security |
| 11 | Complete a purchase with keyboard only | System | Non-functional | Accessibility |
| 12 | Run the purchase on Safari and on an Android phone | System | Non-functional | Compatibility |
| 13 | Store manager confirms the checkout matches the business process | Acceptance | Functional | UAT |
| 14 | Review the product brief for missing rules | — | — | Static testing |
| 15 | 45 minutes exploring the cart with no script | System | Both | Exploratory |

## One build, four checks (the story to tell in class)

```
New build 2.4.1 arrives with the fix for BUG-03 (cart badge wrong)

1. SMOKE      Do login, list, cart, checkout open?      → yes, build accepted
2. RETEST     Repeat BUG-03's exact steps               → badge correct, bug verified
3. SANITY     Explore the cart area properly             → OK
4. REGRESSION Re-run cart + checkout + order total tests → one failure: tax wrong → new bug
```

## Test pyramid for this product

| Level | Example tests | How many |
| --- | --- | --- |
| UI end-to-end | Full purchase, login errors | Few (10-20) |
| API / integration | Cart service, order service | More (50+) |
| Unit | Tax calculation, sorting function, validators | Most (200+) |
