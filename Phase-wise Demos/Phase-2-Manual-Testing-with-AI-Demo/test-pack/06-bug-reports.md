# 06 · Bug reports and log analysis (Day 13)

> **Worked example.** Results below show what a good report looks like. Demo users on the live site change over time, so confirm every finding live before presenting it as fact.

## From rough notes to report (BUG-11)

**Rough notes:** `prob user checkout - last name wont type?? chrome. typed Rao, disappears or wrong letter`

**AI draft (prompt P6) with gaps:**

| Field | Value |
| --- | --- |
| Title | Last name field does not keep typed text on checkout for problem_user |
| Environment | Chrome [TO FILL: version], [TO FILL: OS], https://www.saucedemo.com |
| Steps | 1. Log in as problem_user 2. Add an item 3. Open cart, click Checkout 4. Type "Rao" in Last Name |
| Expected | Last name shows "Rao" |
| Actual | [TO FILL: exactly what appears] |
| Suggested severity | Critical: checkout cannot be completed for this user (no workaround) |

**After reproducing (final):** Environment: Chrome 131, Windows 11. Actual: the last name field stays empty or shows a single wrong letter; Continue then shows "Error: Last Name is required". Reproducibility 5/5. Severity Critical, priority P1.

## BUG-12

| Field | Value |
| --- | --- |
| Title | "Add to cart" does nothing for some products when logged in as problem_user |
| Steps | 1. Log in as problem_user 2. Click "Add to cart" on each product |
| Expected | Each button changes to "Remove"; badge counts up |
| Actual | For some products (e.g. Sauce Labs Bolt T-Shirt) nothing changes |
| Severity / Priority | Major / P2: other products work (workaround) |

## BUG-13

| Field | Value |
| --- | --- |
| Title | Order is not completed after clicking Finish as error_user |
| Steps | 1. Log in as error_user 2. Add an item 3. Checkout with valid details 4. Click Finish |
| Expected | "Thank you for your order!" |
| Actual | Stays on the overview (confirm on the current site) |
| Severity / Priority | Critical / P1 |

## Log analysis with AI (prompt P7) — fictional, masked log

```
TypeError: Cannot read properties of undefined (reading 'percent')
    at calculateTotal (pricing.js:41:34)
    at placeOrder (checkout.js:88:17)
```

**AI's answer:** `calculateTotal` reads `discount.percent`, but `discount` is undefined for users without a discount; checkout calls it at line 88. Check that `calculateTotal` handles a missing discount.

**Verdict:** correct and grounded in the trace. It also suggested "the database may be down", which the log does not support: removed.

## Triage outcome (mock meeting)

| Bug | Valid? | Severity | Priority | Decision |
| --- | --- | --- | --- | --- |
| BUG-11 | Yes | Critical | P1 | Fix this sprint |
| BUG-12 | Yes | Major | P2 | Fix this sprint |
| BUG-13 | Yes | Critical | P1 | Fix this sprint; retest before release |
