# Working on ShopEasy like a real project team

In a company you will not get a script that says "click here". You get a backlog, a test plan, a framework, a CI pipeline and a team. This guide is how the course's project days run, so the first week at a job feels familiar.

## Team roles (in groups of 3 to 4)

| Role | Owns |
| --- | --- |
| QA lead | Test plan, risk list, daily stand-up, final test summary |
| API tester | API tests and contracts |
| UI tester | Page objects and UI tests |
| CI and quality | Pipeline, reports, flaky-test watch, accessibility and visual checks |

Rotate roles each project day.

## Board

Use a GitHub Project (or Jira) board with columns **To do, In progress, In review, Done**. One card per story (REQ-...) or test task.

## Daily stand-up (10 minutes)

Each person: what I finished, what I will do today, what blocks me. Bugs found yesterday go to the board.

## Git workflow

```bash
git switch -c test/REQ-CART-03-first10         # one branch per card
# ... write tests, run them ...
pytest -m "smoke" -n 4                          # must pass before you push
git add tests/ framework/
git commit -m "Add FIRST10 coupon API and UI tests (REQ-CART-03)"
git push -u origin test/REQ-CART-03-first10     # then open a pull request
```

## Pull request checklist

- [ ] Test names say the behaviour (`test_first10_only_for_the_first_order`).
- [ ] Requirement ID in the module docstring or the PR description.
- [ ] No `time.sleep`, `wait_for_timeout`, `force=True` or `networkidle`.
- [ ] Each test creates its own data and passes alone, in any order, and with `-n 4`.
- [ ] New locators are in page objects; tests have no raw selectors.
- [ ] Broken on purpose once: it fails when the feature is wrong.
- [ ] CI is green; the reviewer read the code, not just the result.

## Definition of done (for a story)

Every acceptance criterion has a passing automated test (or a written manual check), the traceability matrix is updated, found bugs are reported, and the tests run in CI.

## End of the sprint: test summary report

One page: what was tested (requirements covered), results (passed, failed, blocked), bugs (by severity, open and fixed), risks left, and your recommendation: release or not, and why.
