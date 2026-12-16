# Day 55: Project Sprint 1: Plan and Set Up

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

For the next three days you work like a real QA team on a real product: **ShopEasy**, release 1.0. Today is sprint planning: form a team, meet the product, review the requirements, rank the risks, adapt the test plan, explore the app for bugs, and set up the board, the repository and the pipeline. Tomorrow you build tests; the day after, you stabilise, report and demo.

| Block | Time | What happens |
| --- | --- | --- |
| Kick-off | 20 min | Teams and roles, the product demo, the sprint goal |
| Requirements review | 30 min | Read the requirements as a tester: questions and gaps |
| Risks and test plan | 30 min | Rank the risks; adapt the test plan |
| Exploratory testing | 50 min | Two charters on ShopEasy in bugs mode; bug reports |
| Set-up | 35 min | Board, repository, pipeline, framework running for everyone |

**Learning objectives.** After today you can:

1. Work in a QA team with clear roles and a shared board.
2. Review requirements and turn gaps into questions for the business.
3. Rank product risks and plan testing around them.
4. Run time-boxed exploratory sessions and report what you find.
5. Set up a team's test repository, pipeline and board from scratch.

**Before you start.** Days 53 and 54 done. Read the [real-time project's README](../../Real-Time-Project/README.md) and the [sprint guide](../../Real-Time-Project/docs/sprint-guide.md). Groups of 3 or 4.

## At work: where today's skill is used

> 🏢 **At work.** On your first day in a new QA job, nobody gives you a script that says "click here". You get access to a repository, a board full of stories, a test plan to update, and a stand-up tomorrow at 10. The people who succeed ask good questions about the requirements on day one, find the riskiest areas first, and have the tests running by the end of the week. These three days rehearse exactly that.

## 1. The sprint

**Sprint goal:** "ShopEasy release 1.0 is tested well enough that we can recommend, with evidence, whether to release it."

| Day | Focus | Done when |
| --- | --- | --- |
| 55 (today) | Plan and set up | Board, risk list, test plan, CI green, first bug reports |
| 56 | Build the tests | At least 10 new tests merged through reviewed pull requests; traceability updated |
| 57 | CI, bug hunt and demo | Suite stable in parallel; bugs-mode analysis; test summary report; demo |

## 2. Teams and roles

Use the roles from the [sprint guide](../../Real-Time-Project/docs/sprint-guide.md), rotating each day:

| Role | Owns today |
| --- | --- |
| QA lead | The board, the risk list, the test plan, keeping time |
| API tester | Requirement questions about rules and data; API set-up |
| UI tester | Exploratory charter on the shopping journey |
| CI and quality | Repository, pipeline, everyone's framework running |

Agree a team name, a channel for questions (the instructor plays the **product owner**: only the product owner answers questions about how ShopEasy should behave), and a stand-up time for tomorrow.

**Studying on your own?** Play every role yourself, one per hour, and keep a "product owner log": for each question, write the answer you would expect, mark it as an **assumption**, and test against requirements.md. In a real team, an untested assumption is a risk to raise, so list your assumptions in the test summary report on Day 57.

## 3. Meet the product (product owner demo)

The instructor demonstrates ShopEasy as the product owner: a customer's purchase with FIRST10 and express delivery, a cancellation, a return, the admin area. Take notes as a tester: what could go wrong at each step?

## 4. Requirements review (30 min)

Read [requirements.md](../../Real-Time-Project/docs/requirements.md) with Day 8's eyes. For each area, write questions where the requirement is unclear, incomplete or untestable. Examples to start you:

| Requirement | Question for the product owner |
| --- | --- |
| REQ-ORD-03 "within 14 days of delivery" | Calendar days or 24-hour periods? In which time zone? |
| REQ-CHK-02 "cash on delivery under Rs 5,000" | Is the limit checked on the total with delivery, or the subtotal? What about exactly Rs 5,000? |
| REQ-CART-03 FIRST10 | What happens to the discount if the customer later cancels their first order? |
| REQ-CAT-05 "Only N left" | Is the stock count reserved while the product is in someone's cart? |

Send your top five questions to the product owner; record the answers in your team's notes. Unanswered questions are risks.

## 5. Risks and test plan (30 min)

Rank risks by **impact** (money, privacy, legal, customers lost) and **likelihood** (complex rules, new code, many paths):

| Risk | Impact | Likelihood | Priority |
| --- | --- | --- | --- |
| Wrong totals (coupon cap, delivery, rounding) | High | Medium | 1 |
| A customer sees another customer's orders | High | Low | 1 |
| Stock wrong after cancel or failure (overselling) | High | Medium | 1 |
| Checkout validation lets bad addresses through | Medium | Medium | 2 |
| ... your own | | | |

Then adapt [test-plan.md](../../Real-Time-Project/docs/test-plan.md) for your team: scope, the pyramid (which checks at which level), entry and exit criteria, and who does what this sprint.

## 6. Exploratory testing in bugs mode (50 min)

Start ShopEasy with its deliberate bugs, **without** looking at the answer key:

```bash
cd Real-Time-Project/shopeasy-app
SHOPEASY_BUGS=1 python -m shopeasy_app --reset      # PowerShell: $env:SHOPEASY_BUGS="1"; python -m shopeasy_app --reset
```

Two 20-minute charters (Day 12), in pairs:

- **Charter A:** "Explore the cart and checkout with coupons, delivery options and payment methods, to discover wrong totals and rules that are not enforced."
- **Charter B:** "Explore stock, search and the admin area, using boundary values and the API at /docs, to discover data that ends up wrong."

Write each bug with the [bug report template](../../Real-Time-Project/docs/bug-reports.md) and the requirement ID; put them on the board. Ten minutes at the end: compare bugs between pairs.

## 7. Set-up (35 min)

1. **Repository:** one repository per team with the `Real-Time-Project` folder (Day 53). Everyone clones it and runs `pytest -m smoke` locally.
2. **Pipeline:** the GitHub Actions workflow from Day 53, green on `main`. Branch protection on.
3. **Board:** a GitHub Project with To do, In progress, In review, Done. One card per risk area, per question, per bug.
4. **Coverage map:** open [traceability.md](../../Real-Time-Project/docs/traceability.md) and mark which requirements your risk list says need **more** tests. These become tomorrow's cards.

## 8. Deliverables (end of day)

- [ ] Board set up, with cards for risks, open questions and bugs.
- [ ] Risk list ranked; test plan adapted and committed.
- [ ] At least 3 bug reports from exploratory testing.
- [ ] Repository and pipeline green; every team member runs the smoke tests locally.

## 9. Interview questions with model answers

<details><summary>1. You join a project with no test plan. What do you do in your first week?</summary>

Learn the product from users' and the product owner's point of view, read the requirements and ask questions about gaps, rank the risks with the team, explore the riskiest areas by hand, check what automated tests exist and whether they run in CI, and write a short test plan that focuses effort on the top risks. Then start automating the most valuable checks.

</details>

<details><summary>2. How do you prioritise what to test when there is not enough time?</summary>

By risk: the impact if it fails (money, privacy, safety, legal, reputation) times the likelihood (complexity, change, history of bugs). High-risk areas get deep and automated testing first; low-risk areas get a quick smoke check or are accepted as a known risk, written down for the release decision.

</details>

## 10. Recap

1. A sprint has a goal, a board and roles; questions about the product go to the product owner.
2. Review requirements first: gaps are risks.
3. Rank risks by impact and likelihood; plan testing around the top ones.
4. Exploratory charters find bugs scripts do not imagine; report each with its requirement.
5. By the end of day one, everyone's tests run locally and in CI.
