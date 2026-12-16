# 03 · Test design techniques on the checkout and login (Day 3)

## 1. Equivalence partitioning + boundary values: postal code (REQ-08: 3 to 10 characters)

| Partition | Example | Expected |
| --- | --- | --- |
| Empty | "" | Error: Postal Code is required |
| Too short (1-2) | "56" | Reject |
| Valid length (3-10) | "560001" | Accept |
| Too long (11+) | "56000156000" | Reject |
| Invalid characters | "5600#1" | Reject |

| Boundary (3-value) | Length | Expected |
| --- | --- | --- |
| "56" | 2 | Reject |
| "560" | 3 | Accept |
| "5600" | 4 | Accept |
| "560001234" | 9 | Accept |
| "5600012345" | 10 | Accept |
| "56000123456" | 11 | Reject |

**Live finding:** the real site accepts lengths 2 and 11 and special characters. Discussion: is REQ-08 really a requirement for this site? Testers raise this as a question to the product owner, not straight away as a bug.

## 2. Decision table: discounts (REQ-11)

| Conditions / Actions | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Member? | Y | Y | Y | Y | N | N | N | N |
| Order over $50? | Y | Y | N | N | Y | Y | N | N |
| Coupon? | Y | N | Y | N | Y | N | Y | N |
| **Free shipping** | Y | Y | Y | Y | N | N | N | N |
| **10% off** | Y | Y | N | N | Y | Y | N | N |
| **Extra 5% coupon** | Y | N | Y | N | N | N | N | N |

**Gap found:** R5 and R7: a non-member enters a coupon. Is it silently ignored, or is an error shown? Question for the product owner.

## 3. State transition: lockout (REQ-03)

| # | Current state | Event | Expected next state |
| --- | --- | --- | --- |
| T1 | Active, 0 fails | Correct password | Logged in |
| T2 | Active, 0 fails | Wrong password | 1 fail |
| T3 | 1 fail | Wrong password | 2 fails |
| T4 | 2 fails | Correct password | Logged in, counter reset |
| T5 | 2 fails | Wrong password | Locked |
| T6 | Locked | Correct password | Still locked (invalid transition) |
| T7 | Locked | 15 minutes pass | Active, 0 fails |

## 4. Error guessing checklist (try live)

| Idea | What to watch |
| --- | --- |
| Double-click "Finish" | Only one order? |
| Back button after "Finish" | Order re-submitted? Cart reappears? |
| Refresh on the overview page | Totals still right? |
| Two tabs: remove item in one, finish in the other | Removed item in the order? |
| Spaces only in first name | Accepted as a name? |
| 500-character last name | Layout breaks? |
| Paste "<script>alert(1)</script>" into first name | Script runs? (it must not) |
| Open `/checkout-step-two.html` directly with an empty cart | Can an empty order be placed? |

## 5. Summary: which technique found what

| Technique | Tests designed | Most valuable finding |
| --- | --- | --- |
| EP + BVA | 11 | Site has no postal code validation |
| Decision table | 8 | Coupon rule for non-members missing |
| State transition | 7 | Need to test the 15-minute unlock |
| Error guessing | 8 | Empty-cart checkout via direct URL |
