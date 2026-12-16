# Day 57: Project Sprint 3: CI, Bug Hunt and Demo

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

The last sprint day: make the suite trustworthy, measure how well it catches bugs, write the test summary report, and present your recommendation to the product owner: release ShopEasy 1.0 or not, with evidence. Then look back at how the team worked.

| Block | Time | What happens |
| --- | --- | --- |
| Stand-up | 10 min | Status and blockers |
| Stabilise | 35 min | Parallel and repeated runs; fix or quarantine flaky tests; CI green |
| Bug-hunt analysis | 30 min | Run the suite against bugs mode; which bugs are caught, which are missed and why |
| Test summary report | 35 min | Results, coverage, bugs, risks, recommendation |
| Demo | 30 min | 10 minutes per team for the product owner |
| Retrospective | 15 min | Start, stop, continue |

**Learning objectives.** After today you can:

1. Prove a suite is stable before trusting it.
2. Measure a suite's ability to catch bugs (a simple form of mutation testing).
3. Write a test summary report with a clear release recommendation.
4. Present test results to a non-technical audience.
5. Run a useful retrospective.

**Before you start.** Day 56 done: your new tests are merged and CI is green.

## At work: where today's skill is used

> 🏢 **At work.** The release meeting is at 4 pm. The product owner does not want to know how many tests ran; they want to know: "Can we release? What could go wrong? What did you not test?" A one-page summary with evidence answers that in two minutes; 400 green dots do not.

## 1. Stabilise (35 min)

```bash
pytest -n 4                       # everything, in parallel
pytest -n 4 --count 3 -m "not visual"     # every test three times (pip install pytest-repeat)
pytest -m smoke --browser firefox --browser webkit
```

Any test that fails even once is flaky until proven otherwise. Find the root cause with its trace (Day 26) and fix it. If it cannot be fixed today: mark it `@pytest.mark.quarantine` (register the marker in `pytest.ini`, and run the normal suite with `-m "not quarantine"`), open a card, and write it in the report as a known gap. Do not leave a red pipeline.

## 2. Bug-hunt analysis (30 min)

```bash
pytest --bugs-mode -n 4 -m "not visual" -q
```

ShopEasy's bugs mode switches on seven deliberate bugs. Now open the [answer key](../../Real-Time-Project/docs/bugs-mode.md) and fill in:

| Bug | Found in exploratory testing (Day 55)? | Caught by the suite? By which test? | If missed: why, and which test would catch it? |
| --- | --- | --- | --- |
| 1 FIRST10 not capped | | | |
| 2 Cash on delivery for Rs 5,000+ | | | |
| ... | | | |

This is a simple form of **mutation testing**: put known bugs into the product and count how many the tests catch. A suite that catches 7 of 7 is trustworthy for these rules; every miss is a missing or weak test. Add the missing tests if time allows.

## 3. Test summary report (35 min)

One page, for the product owner. Template:

```
ShopEasy 1.0: test summary report                     Team: ______   Date: ______

1. Scope        What we tested (requirement areas), in which browsers and devices,
                and what we did NOT test (and why).
2. Results      Automated: ___ tests, ___ passed, ___ failed, ___ quarantined.
                Run in CI: link. Parallel and repeated runs: stable / not stable.
                Exploratory: ___ sessions, ___ bugs found.
3. Coverage     Requirements with tests: ___ of ___ (traceability.md). Gaps: ______
4. Bugs         Open: ___ (by severity). Fixed during the sprint: ___. Top 3 with links.
5. Bug hunt     The suite caught ___ of 7 deliberate bugs. Missed: ______ (and the tests we added).
6. Risks left   What could still go wrong in production, and how likely; open questions and
                assumptions the product owner has not confirmed.
7. Recommendation  RELEASE / RELEASE WITH CONDITIONS / DO NOT RELEASE, and why, in two sentences.
```

## 4. Demo (10 minutes per team)

1. The recommendation first (30 seconds).
2. The risk list and how you tested the top risks (2 minutes).
3. Live: CI run with a report and one trace; one test that caught a bug (3 minutes).
4. Bug hunt results (2 minutes).
5. Gaps and what you would do in the next sprint (1 minute).
6. Questions (1.5 minutes).

## 5. Retrospective (15 min)

Each person writes on three sticky notes (or a shared board): **start** (something to begin doing), **stop** (something that hurt), **continue** (something that worked). Group them, choose one action for the capstone, and write it down.

## 6. Assessment

| Area | Points (of 20, scaled to the project sprint's 15% of the course grade) |
| --- | --- |
| Planning: risks, questions, test plan | 3 |
| Tests: quality, independence, level, reviews | 6 |
| CI and stability: green, parallel, evidence | 3 |
| Bugs: exploratory reports and bug-hunt analysis | 3 |
| Test summary report and recommendation | 3 |
| Demo and teamwork | 2 |

## 7. Interview questions with model answers

<details><summary>1. Tell me about a project where you tested a web application end to end.</summary>

Use the sprint: the product (ShopEasy, a web shop with a REST API), your role, the risk-based plan, what you automated at which level (API, UI, hybrid, accessibility, visual), how it ran (Playwright and Pytest, in parallel, in GitHub Actions with reports and traces), the bugs you found (with one concrete example), how you measured the suite (it caught N of 7 seeded bugs), and your release recommendation. Keep it to two minutes, then offer details.

</details>

<details><summary>2. How do you know your automated tests are good, not just green?</summary>

They fail when the product is wrong: each test is broken on purpose once, and the suite is run against a build with known bugs (mutation testing) to count how many it catches. They are stable in parallel and repeated runs, they cover the top risks (traceability), and their failures come with evidence that makes them quick to diagnose.

</details>

<details><summary>3. What goes into a test summary report?</summary>

Scope (tested and not tested), results, coverage against requirements, open bugs by severity, remaining risks, and a clear recommendation with the reason, written for the person who decides about the release.

</details>

## 8. Recap

1. Stabilise before you trust: parallel, repeated, cross-browser.
2. Seeded bugs measure whether the suite really catches problems.
3. A one-page summary with a recommendation beats a list of green tests.
4. Demo the decision first, then the evidence.
5. A retrospective turns this sprint's lessons into the next one's habits.
