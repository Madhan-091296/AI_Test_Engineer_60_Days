# Bug reports

Use this template for every bug. Then read the three real bugs below: the automated tests found them in ShopEasy while the course was being built, and they were fixed. They are exactly the kind of bugs you will find at work.

## Template

```
ID:            BUG-<number>
Title:         <what is wrong, where, in one line>
Requirement:   REQ-...
Severity:      Critical / High / Medium / Low   (impact on the user or the business)
Priority:      P1 / P2 / P3                     (how soon it must be fixed)
Environment:   app version or commit, browser and version, TEST_ENV, bugs mode on/off
Preconditions: <user, data, state>
Steps:         1. ... 2. ... 3. ...
Expected:      <from the requirement>
Actual:        <what happened, with exact messages and numbers>
Frequency:     always / 3 out of 10 runs / once
Evidence:      failing test name, trace.zip, screenshot, request and response
Notes:         <root cause if known, workaround>
```

## BUG-001: Account never locks after five wrong passwords

| | |
| --- | --- |
| Requirement | REQ-AUTH-03 |
| Severity / Priority | High / P1 (security: unlimited password guessing) |
| Found by | `test_five_failures_lock_the_account` (developer test) |
| Steps | 1. Log in as ravi@shopeasy.test with a wrong password 5 times. 2. Log in with the right password. |
| Expected | "Your account is locked. Contact support." (423) |
| Actual | Login succeeds (200). |
| Root cause | The failed-login counter was saved inside the same database transaction that then raised the "wrong password" error, so the error rolled the counter back every time. |
| Fix | Save the counter, finish the transaction, then return the error. |
| Lesson | A rule can look implemented in the code and still never work. Only a test that repeats the action 5 times and checks the 6th finds it. |

## BUG-002: A return on day 14 is refused

| | |
| --- | --- |
| Requirement | REQ-ORD-03 (returns within 14 days, day 14 included) |
| Severity / Priority | Medium / P2 |
| Found by | `test_return_window_is_14_days[14-True]` (boundary value test) |
| Steps | 1. Place an order. 2. Mark it delivered 14 days ago. 3. Request a return. |
| Expected | Status becomes "Return requested". |
| Actual | 409 "Returns are possible within 14 days of delivery." |
| Root cause | The code compared exact timestamps; a few milliseconds after "exactly 14 days" counted as day 15. The business rule is about calendar days. |
| Fix | Compare dates, not timestamps. |
| Lesson | Boundary value analysis (Day 3) finds bugs that typical values never touch. Test the day before, on and after every limit. |

## BUG-003: Products appear twice when searching quickly after login

| | |
| --- | --- |
| Requirement | REQ-CAT-02 |
| Severity / Priority | Medium / P2 |
| Found by | `test_first_purchase_with_coupon_and_express_delivery`: Playwright refused to click "Add to cart" because two cards matched (strict mode violation) |
| Steps | 1. Log in. 2. Immediately search for "headphones" while the first list is still loading. |
| Expected | One "Noise Cancelling Headphones" card. |
| Actual | The card appears twice: the first (slower) list response was drawn after the search results. |
| Frequency | Only when the search starts within about 300 ms of the page load: a race condition. |
| Root cause | Both responses were drawn; nothing ignored the older, outdated one. |
| Fix | Number each request and draw only the newest one's response. |
| Lesson | Playwright's strict mode is not just a test annoyance: "resolved to 2 elements" can be a real product bug. Read the error before "fixing" the locator. |
