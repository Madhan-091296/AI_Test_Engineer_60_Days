# 07 · Test plan, RTM and summary report (Day 13)

## Test plan: release 3.2, checkout journey

| Section | Content |
| --- | --- |
| Objective | Confirm the checkout journey works for all supported users before release 3.2 |
| In scope | Checkout information, overview totals, finish, cancel, cart after order; users standard_user, problem_user, error_user |
| Out of scope | Payment (not in product), emails, performance testing beyond page load checks |
| Approach | Scripted test cases (03), data-driven inputs (04), one exploratory session (05); techniques: EP, BVA, error guessing |
| Environments | https://www.saucedemo.com; Chrome and Firefox latest; one Android phone (Chrome) |
| Entry criteria | Build deployed; smoke tests (login, cart, checkout open) pass |
| Exit criteria | 100% of High test cases executed; no open Critical bugs; pass rate ≥ 90% |
| Suspension | Smoke fails, or login unavailable for over 1 hour |
| Deliverables | Test cases with results, bug reports, this summary |
| Schedule | Day 1: execution; Day 2: exploratory + retest; Day 3: regression + summary |
| Risks | Known defects for problem_user and error_user → test them first; public demo site may change → confirm behaviour daily |

Review note: the AI draft included "Testing will be thorough and comprehensive" and "Jenkins pipeline" (not used): both removed.

## Requirements traceability matrix (example results)

| Req / AC | Scenarios | Test cases | Result | Defects |
| --- | --- | --- | --- | --- |
| AC1 required fields | S09-S13 | TC-CHK-08 to 12 | 5 pass | — |
| AC2 totals | S03-S06 | TC-CHK-02 to 06 | 5 pass | — |
| AC3 finish | S07 | TC-CHK-01 | Pass | — |
| AC4 cancel | S17, S18 | TC-CHK-16, 17 | 2 pass | — |
| AC5 empty cart | S08 | TC-CHK-07 | Pass | — |
| Risk: problem_user | S23 | TC-CHK-20 | Fail | BUG-11 |
| Risk: empty-cart order | S21 | TC-CHK-19 | Question | Q to PO |

## Test summary report (example numbers for the demo)

| Metric | Value |
| --- | --- |
| Planned / executed | 20 / 20 → execution 100% |
| Passed / failed / blocked | 17 / 2 / 1 → pass rate 17/19 executed with a result = 89.5% |
| Bugs | 3 (2 Critical, 1 Major); 0 fixed yet |
| Requirement coverage | 5/5 acceptance criteria covered |

**Recommendation: No-go** for users like problem_user and error_user until BUG-11 and BUG-13 are fixed and retested. Go for the standard journey: all AC tests pass.

> These numbers are a worked example for teaching the calculations. Replace them with your real execution results.
