# Day 56: Project Sprint 2: Build the Tests

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today the team builds: each person takes cards from the backlog, writes tests in the real-time framework, opens pull requests, and reviews each other's code against the team's checklist. The backlog below lists requirements the framework does not yet cover well, so every test you write adds real coverage.

| Block | Time | What happens |
| --- | --- | --- |
| Stand-up | 10 min | Yesterday, today, blockers |
| Build, round 1 | 70 min | Pick cards, write tests, open pull requests |
| Reviews | 25 min | Review each other's pull requests with the checklist; fix and merge |
| Build, round 2 | 50 min | More cards; at least one API, one UI and one hybrid test per person |
| Traceability and bugs | 15 min | Update the matrix; report any bug the new tests find |

**Learning objectives.** After today you can:

1. Turn a requirement into automated tests at the right level.
2. Extend a professional framework following its conventions.
3. Review a pull request for correctness, reliability and readability.
4. Keep the traceability matrix and the board up to date.
5. Report bugs found by automated tests with evidence.

**Before you start.** Day 55 done: your board, risk list and pipeline are ready.

## At work: where today's skill is used

> 🏢 **At work.** A new tester's first pull request adds twelve tests. The reviewer asks three questions: "Would this test fail if the rule were broken? Does it pass alone and in parallel? Could a manual tester read it?" Two tests change, one is deleted, and the rest are merged. That review habit is what keeps a suite trustworthy for years.

## 1. Stand-up (10 min)

Each person, one minute: what I finished yesterday, what I will do today, what blocks me. The QA lead moves cards on the board.

## 2. The backlog

Cards for requirements the framework covers thinly or not at all. Each card says what to prove; choose the level (API, UI, hybrid) with the test pyramid in mind.

| Card | Requirement | Prove that... | Suggested level |
| --- | --- | --- | --- |
| 1 | REQ-CHK-03 | An order with two different products lists both, with quantities, on the order page | Hybrid (API cart, UI order page) |
| 2 | REQ-ORD-03 | A delivered order can be returned **in the UI** on day 14 and not on day 15 | Hybrid (test-support API + UI) |
| 3 | REQ-REV-01 | Writing a 1-star review lowers the product's average rating shown on the page | UI + API check |
| 4 | REQ-ADMIN-01 | The admin can **edit** a product's price, and customers see the new price | UI (two contexts) |
| 5 | REQ-CART-01 | The product page refuses quantity 11 and quantity 0 | UI |
| 6 | REQ-AUTH-01 | Every registration error is shown next to its field; the form keeps what was typed | UI |
| 7 | REQ-PROF-01 | A JPG photo is accepted; a 1 MB + 1 byte PNG is refused | UI |
| 8 | REQ-CAT-01 | Previous and Next buttons are disabled at the first and last page | UI |
| 9 | REQ-CAT-04 | Sorting by name A to Z and Z to A | API + UI |
| 10 | REQ-ORD-01 | The CSV export has one row per order, newest first, with correct totals, for a customer with 3 orders | Hybrid |
| 11 | REQ-CHK-02 | Net banking without choosing a bank shows "Choose your bank." | UI |
| 12 | REQ-NFR-01 | A keyboard-only checkout is possible from cart to confirmation | UI (a11y) |
| 13 | REQ-NFR-03 | The checkout's Place order button is visible and not covered on an iPhone SE | UI (mobile) |
| 14 | REQ-ADMIN-02 | An admin cannot move a Cancelled order to Shipped (API) | API |
| 15 | REQ-NFR-02 | A review containing a script is shown as text after a reload (stored XSS) and the API returns it unchanged | UI + API (security) |

Your own risk list from Day 55 may add cards. Agree with the QA lead who takes what.

## 3. How to build a card

1. Read the requirement and the existing tests for it (`pytest --collect-only -q -k <word>`).
2. Write the test in the framework's style ([framework guide](../../Real-Time-Project/shopeasy-playwright-framework/docs/framework-guide.md)): fixtures for data (`customer`, `product_factory`), set-up through the API, page objects for the UI, `expect` for checks.
3. Run it alone, then the file, then with `-n 4`.
4. **Break it on purpose** (change the expected value) and see it fail. Put it back.
5. Run it against bugs mode: `pytest -k <name> --bugs-mode`. Does it catch any deliberate bug?
6. Branch, commit with the requirement ID in the message, push, open a pull request.

## 4. Reviewing a pull request (25 min)

Use the checklist from the [sprint guide](../../Real-Time-Project/docs/sprint-guide.md). For each pull request, the reviewer writes at least one comment, even if it is "this name is perfect, merge". Typical findings:

| Finding | Why it matters |
| --- | --- |
| A test checks that an element exists, not its text | Would pass with the wrong value |
| `time.sleep` or `wait_for_timeout` | Slow and flaky |
| Data from the seed users (Asha) is changed | Breaks other tests and repeated runs |
| A raw locator in a test | Belongs in a page object |
| No check that something did NOT happen (no order placed) | Half the expected result is untested |
| Test name says "test_1" | Nobody knows what failed |

Fix, re-run CI, merge. The QA lead moves the card to Done.

## 5. Traceability and bugs (15 min)

Add every new test to [traceability.md](../../Real-Time-Project/docs/traceability.md) next to its requirement. If a new test found a bug (in bugs mode or in the normal app), write the bug report with the failing test name and the trace as evidence.

## 6. Deliverables (end of day)

- [ ] At least 10 new tests merged through reviewed pull requests (at least one API, one UI and one hybrid test per person).
- [ ] Every new test passes alone, in the full suite, and with `-n 4`.
- [ ] Traceability updated; new bugs reported with evidence.
- [ ] Board up to date.

## 7. Interview questions with model answers

<details><summary>1. What do you look for when you review someone's test code?</summary>

That the test would fail if the feature were broken (strong, exact checks, including what must not happen), that it is independent (own data, passes alone, in any order and in parallel), that it waits correctly (no sleeps), that it follows the framework (page objects, fixtures, builders), and that its name and steps read like the test case. Also secrets, hard-coded data, and anything that makes it slow.

</details>

<details><summary>2. How do you decide whether to test a rule at the API or the UI level?</summary>

Test the rule itself at the lowest level that can prove it, usually the API: faster and more precise. Add a UI test when what the user sees matters (the message, the layout, the flow), using the API to set up data. Keep end-to-end journeys for the few most important paths.

</details>

## 8. Recap

1. Cards come from requirements and risks; choose the level with the pyramid.
2. Build in the framework's style: API set-up, page objects, `expect`.
3. Every test is broken on purpose once and run with `-n 4`.
4. Reviews keep the suite trustworthy; every pull request gets a real comment.
5. Traceability and bug reports are part of done.
