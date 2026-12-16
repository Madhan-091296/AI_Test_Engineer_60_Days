# ShopEasy release 1.0: test plan

| | |
| --- | --- |
| Product | ShopEasy web shop and REST API, release 1.0 |
| Prepared by | QA team (you) |
| Requirements | [requirements.md](requirements.md) |
| Status | Approved for the project sprint |

## 1. Scope

**In scope:** accounts, catalogue, reviews, cart and coupon, checkout and payments, orders (cancel, return, CSV), admin, profile photo, help centre; the REST API; accessibility (WCAG 2.2 AA), basic security, responsive layout in Chromium, Firefox and WebKit.

**Out of scope:** real payment gateways (ShopEasy only validates card numbers), e-mail, load testing (see section 8), native mobile apps.

## 2. Approach: the test pyramid

| Level | Who | What | Tool | Where |
| --- | --- | --- | --- | --- |
| Unit and service | Developers | Every business rule, in milliseconds | Pytest + FastAPI TestClient | `shopeasy-app/tests` (26 tests) |
| API | QA | Every rule and error through the public API, contracts | Playwright `APIRequestContext` + Pytest | `tests/api` (about 90 tests) |
| UI | QA | What the user sees and does: forms, messages, dialogs, frames, files, mocks | Playwright + Pytest, Page Object Model | `tests/ui` (about 70 tests) |
| End-to-end | QA | A few complete journeys, UI and API together | Playwright | `tests/e2e` |
| Non-functional | QA | Accessibility, visual, responsive, security checks | axe-core, screenshots, device emulation | `tests/a11y`, `tests/visual` |
| Exploratory | QA | What scripts cannot imagine: charters of 45 minutes | Notes + DevTools | session reports |

Rules of thumb: test each rule at the lowest level that can prove it; the UI tests check that the screen shows the rule correctly; keep end-to-end journeys few and valuable.

## 3. Test data

- Seed data (5 users, 12 products) is loaded when the app starts. The test run never changes seed users.
- Each test creates its own customer (unique email) and, when it needs stock or prices under control, its own products; products are deleted afterwards.
- Time-based rules (the 14-day return window) use the test-support endpoint `/api/test/orders/{number}/delivered?days_ago=N`, available only in test mode.

## 4. Environments

| Name | How | Used for |
| --- | --- | --- |
| local (default) | The framework starts a private ShopEasy per test worker, with its own database | Daily work, CI |
| dev | ShopEasy you started yourself (`TEST_ENV=dev`) | Exploring, debugging with the app's console |
| bugs | `pytest --bugs-mode`: the app starts with 7 deliberate bugs | Practice: does the suite catch them? |

## 5. Entry and exit criteria

**Entry:** the build starts, `/api/health` answers, the smoke suite passes.

**Exit (release):** all smoke and regression tests pass in Chromium, Firefox and WebKit; no open bug of severity Critical or High; every requirement has at least one passing test ([traceability.md](traceability.md)); accessibility scans have no WCAG A/AA violations; known Medium and Low bugs are listed in the release notes.

## 6. Schedule (project sprint)

| Day | Activity |
| --- | --- |
| 1 | Read requirements, explore the app, risk list, test plan review, framework set-up |
| 2 | API and UI tests for the highest risks; first bug reports |
| 3 | Remaining tests, CI pipeline, bugs-mode run, test summary report, demo |

## 7. Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Wrong totals (coupon, delivery, rounding) | Customers overcharged; legal issue | Totals checked at API, UI and end-to-end level |
| Customers see other customers' orders | Privacy breach | Access tests in API and UI, marked `security` |
| Flaky UI tests | Team stops trusting the suite | No fixed waits; each test owns its data; repeated runs before merging |
| Stock wrong after cancel or failure | Overselling | Stock checked after place and cancel |
| Slow API | Users leave; tests time out | Latency simulated in every run; loading states tested |

## 8. Not covered by this plan

Load and stress testing need a dedicated tool (k6, Locust or JMeter) and a production-like environment; they are planned separately with the operations team.

## 9. Deliverables

Test cases (as automated tests), bug reports ([bug-reports.md](bug-reports.md)), CI reports (HTML, JUnit, Allure, Playwright traces), a test summary report at the end of the sprint.
