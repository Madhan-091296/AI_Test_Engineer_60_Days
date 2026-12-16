# Real-Time Project: ShopEasy

A complete, realistic project to practise everything in the course the way it is done at work: a real web shop with a database and a REST API that runs on your own computer, a professional Playwright framework with about 175 automated tests, and the documents a real QA team works with.

Unlike public demo sites, ShopEasy is yours: it never goes down, you can reset its data, look inside its database and code, switch on deliberate bugs, and test rules that public sites do not have (coupons, stock, payments, returns, roles).

## What is inside

| Folder | What it is |
| --- | --- |
| [shopeasy-app/](shopeasy-app/README.md) | The application under test: web pages, REST API (documented at `/docs`), SQLite database, 26 developer unit tests |
| [shopeasy-playwright-framework/](shopeasy-playwright-framework/README.md) | The QA team's Playwright + Pytest framework: API, UI, end-to-end, contract, security, accessibility and visual tests |
| [docs/requirements.md](docs/requirements.md) | User stories and acceptance criteria with IDs (REQ-CART-03...) |
| [docs/test-plan.md](docs/test-plan.md) | Scope, test pyramid, data, environments, entry and exit criteria, risks |
| [docs/traceability.md](docs/traceability.md) | Every requirement and the tests that prove it |
| [docs/bug-reports.md](docs/bug-reports.md) | Bug template and three real bugs the tests found while ShopEasy was built |
| [docs/bugs-mode.md](docs/bugs-mode.md) | A bug hunt: 7 deliberate bugs to find by hand and with the suite |
| [docs/sprint-guide.md](docs/sprint-guide.md) | How to work as a team: board, stand-up, Git branches, pull requests, definition of done |
| [ci/github-actions.yml](ci/github-actions.yml) | The CI pipeline: smoke on every change, full regression in three browsers nightly |
| [docker/](docker/) | A test image (Dockerfile) and the app and tests in two containers (compose.yaml) |
| [postman/](postman/) | A Postman collection for ShopEasy's API with 26 checks, and its environment |
| [course-labs/](course-labs/README.md) | Runnable answers for every lab of Days 20 to 40 of the 60-day course |
| [industry-labs/](industry-labs/README.md) | The labs of the six industry skills modules: SQL checks, BDD scenarios, Locust/JMeter/k6 load tests, a TypeScript Playwright project, AI classifier evaluation, AI red teaming |
| [shopeasy-playwright-framework/broken_examples](shopeasy-playwright-framework/broken_examples/) | Five tests that fail on purpose, for the debugging day |

## Quick start (10 minutes)

```bash
cd Real-Time-Project/shopeasy-playwright-framework
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium firefox webkit

pytest -m smoke                 # the framework starts ShopEasy by itself, then runs the smoke tests
pytest -n 4                     # everything, 4 workers in parallel (about 1 minute)
```

To use the shop yourself, in another terminal:

```bash
cd Real-Time-Project/shopeasy-app
pip install -r requirements.txt
python -m shopeasy_app --reset  # open http://127.0.0.1:8000 and http://127.0.0.1:8000/docs
```

## Where the course uses it

In the [60-day course](../Day-wise%20Notes/README.md):

| Days | What you do with ShopEasy |
| --- | --- |
| 18-24 | DevTools, first Playwright scripts, locators, waiting, tricky elements, a Pytest suite and a page-object framework, all on ShopEasy |
| 25-32 | Codegen and AI, debugging (the broken examples and bugs mode), saved logins and roles, emulation, network mocking and HAR, parallel-safe test data, reports and environments, Framework v1 |
| 33-40 | Postman and Playwright API tests, an API framework with contracts, API + UI tests, visual, mobile, accessibility, performance and security checks |
| 53-54 | CI/CD and Docker for this project |
| 55-57 | A three-day team sprint: plan, build, bug hunt, test summary report and demo |
| Modules 1-4 | SQL checks on ShopEasy's database, BDD scenarios, load tests with Locust, JMeter and k6, and the framework again in Playwright with TypeScript ([industry labs](industry-labs/README.md)) |
| Modules 5-6 | ShopEasy's AI support features: the ticket router's metrics, bias and drift; red teaming the support agent |

## Practice accounts

| Email | Password | Role |
| --- | --- | --- |
| asha@shopeasy.test, ravi@shopeasy.test, meera@shopeasy.test | Passw0rd! | Customer |
| locked@shopeasy.test | Passw0rd! | Locked customer |
| admin@shopeasy.test | Admin@123 | Admin |

Automated tests do not use these customers: each test registers its own, so tests never get in each other's way.

## Planned improvements

Three additions that would make the project feel even more like a first job. Each one is also a good team task.

### 1. Run the CI pipeline on every push

Today the pipeline lives in [ci/github-actions.yml](ci/github-actions.yml) and you copy it into your own repository. Moving it to `.github/workflows/shopeasy-tests.yml` at the root of the course repository would make it run on every push and pull request. Students would then see a real green or red build on each pull request, and learn to read a failed CI run, download its reports and open its Playwright traces.

### 2. A backlog of first-day tickets

At work you get tickets, not answers. A `docs/backlog.md` with cards written like Jira tickets would give students work to pick up, with a requirement ID, acceptance criteria and a definition of done. Some starting cards, taken from gaps in the [traceability matrix](docs/traceability.md):

| Ticket | Task |
| --- | --- |
| QA-101 | Add API tests for REQ-ORD-01 (order history): today it is covered only through the UI |
| QA-102 | Add API tests for REQ-PROF-01 (profile photo upload rules) |
| QA-103 | Add an API test for REQ-CAT-06: what the product list returns when the server fails |
| QA-104 | REQ-ADMIN-02 has one API test: cover every allowed and refused status change |
| QA-105 | Pick a failing test from [broken_examples](shopeasy-playwright-framework/broken_examples/), find the cause from its trace, and fix it without adding a retry or a sleep |
| QA-106 | Run the full suite in Firefox and WebKit and report any differences |

### 3. A sample test summary report

The [sprint guide](docs/sprint-guide.md) asks each team for a one-page test summary report at the end of Days 55-57, but there is no example to follow. A filled-in `docs/test-summary-report.md` would show the expected level of detail: requirements covered, results (passed, failed, blocked), bugs by severity, open risks, and a release recommendation with reasons. A good source is a run of the suite in [bugs mode](docs/bugs-mode.md).
