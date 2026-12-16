# Day 32: Framework v1 Mini Project and AI Code Review

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you bring everything from Phases 3 and 4 together into **Framework v1** for ShopEasy: a hybrid Playwright framework with page objects, data-driven tests, a new customer per test, saved admin login, network mocks, emulation, environments, secrets and reports, reviewed with AI. This is the Phase 4 mini project and the base of your capstone.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 30 min | What "hybrid" means, the Framework v1 checklist, AI code review |
| Mini project | 105 min | Build Framework v1 for ShopEasy |
| Assessment | 15 min | Present your framework (in the next session if needed) |

**Learning objectives.** After today you can:

1. Explain the types of frameworks and what makes one hybrid.
2. Combine everything from Days 19 to 31 into one framework.
3. Use AI to review framework code for naming, duplication, reliability and security.
4. Decide on each review finding, and explain why.
5. Present and defend your framework design.

**Before you start.** Days 23 to 31 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A logistics company's QA lead asks you to present the automation framework to a new team that will start using it next month. They will ask: how is it organised, how do I add a test, how do I run it against staging, where are the reports and traces, how does it run in CI? A good framework answers these questions on its own, and that is what you finish today.

## 1. Framework types

![Hybrid framework](../images/d27-hybrid.svg)

> 💡 **In plain words:** framework types are like ways to organise a library: by step-by-step instructions (scripts), by data tables (data-driven), by keywords anyone can read (keyword-driven), or a sensible mix (hybrid).

| Type | Idea | Example |
| --- | --- | --- |
| Linear (record and playback) | Scripts in a straight line | Codegen output, Day 19 scripts |
| Modular | Reusable functions per module | `login()` helper |
| Data-driven | Same test, many data rows from files | Parametrised tests from CSV |
| Keyword-driven | Steps written as keywords (`Login`, `AddToCart`) in tables | Robot Framework |
| BDD | Tests in Gherkin (Given-When-Then) | pytest-bdd, Behave ([Module 2](../Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md)) |
| **Hybrid** | A mix: POM + data-driven + reusable actions + API setup (+ optional BDD) | Today's framework |

Most real company frameworks are hybrid.

## 2. Framework v1 checklist

| Area | Must have |
| --- | --- |
| Structure | `pages/`, `tests/`, `data/`, `config/`, `utils/`, `conftest.py`, `pytest.ini` |
| Pages | One class per page; components for shared parts; user-facing locators; no assertions in pages |
| Tests | Readable names; independent; `expect` for page checks; smoke and regression markers |
| Data | External CSV/JSON/Excel; parametrised tests; each test creates its own data |
| Login | Saved storage state for logged-in tests; a few real login tests with a clean context |
| Config | Base URL and settings in config; environment variable overrides; no secrets in code |
| Waiting | Auto-waiting and `expect`; no `sleep`, `wait_for_timeout`, `force=True` or `networkidle` |
| Evidence | Screenshot and trace on failure (`pytest.ini`); JavaScript errors collected on key journeys |
| Logging | Log file per run |
| Reporting | HTML or Allure report with screenshots on failure; JUnit XML for CI |
| Run options | Headless by default; `--headed` to watch; parallel run; browser choice |
| Docs | `README.md`: how to install, run, choose an environment, add a test, read a trace |
| Quality | AI code review done; findings fixed or explained |

## 3. AI code review

Before you present, ask AI to review the framework. Review one area at a time and ask for findings, not rewrites:

```
You are a senior SDET doing a code review of a Pytest + Playwright framework.
Review the files below for:
1. Naming: unclear names for tests, methods, variables.
2. Duplication: repeated code that should be a fixture, page method or helper.
3. Reliability: sleeps or wait_for_timeout, force=True, one-time reads in assertions,
   tests that depend on each other, brittle locators.
4. Security: credentials or tokens in code, secrets in logs, auth files committed to Git.
5. Structure: assertions inside page objects, locators inside tests.
List findings as: file, line or function, issue, why it matters, suggested fix.
Do not rewrite whole files.
<files> ... </files>
```

Then for each finding decide: fix, or explain why not. Record this in a table; it is part of your assessment.

Security points AI should catch, and you must fix:

- Passwords in code: move to environment variables or a `.env` file excluded from Git (use `python-dotenv`).
- `auth/*.json` storage state files, HAR files with real data, and `.env` files: add to `.gitignore`.
- Traces and videos uploaded from CI can contain whatever was on screen: do not record real customer data.
- Logging that prints passwords or tokens.

## 4. Mini project: Framework v1 (105 min)

Build Framework v1 for ShopEasy with at least:

- 5 page objects (login, products, cart, checkout, order) and 1 component (the header).
- 20 tests: login (data-driven from CSV), search and sorting, cart (quantity, remove with the dialog, FIRST10, express), checkout (an order and the field errors), one network mock (Day 29), one emulation test (Day 28), one JavaScript-error check (Day 26).
- A new customer per test through the API (Day 30); login tests with a clean context; an admin with a saved storage state (Day 27).
- Environment selection with `TEST_ENV` and a password from the environment, never from code.
- Smoke and regression markers; headless by default; passes with `-n 4 --count 3`.
- HTML or Allure report with failure screenshots; traces kept on failure.
- Log file.
- `README.md`.
- AI review table (at least 8 findings with your decision).

Suggested order: structure and config (15 min), pages and component (25 min), tests (35 min), saved login and evidence (15 min), AI review and fixes (15 min).

### Phase 4 assessment: present your framework (5 minutes each)

1. Folder structure and design choices (1 min).
2. Run the smoke suite live, in parallel (1 min).
3. Show the report with one failure, its screenshot and its trace (1 min).
4. Show 2 AI review findings you fixed and 1 you rejected, with reasons (1 min).
5. Questions (1 min).

| Area | Points (of 10, counted in the 20% mini project weight) |
| --- | --- |
| Structure and POM quality | 3 |
| Test coverage and data-driven tests | 2 |
| Reliability (no fixed waits, independent tests, passes 5 runs in a row and in parallel) | 2 |
| Reporting, evidence and logging | 1 |
| AI review and security | 1 |
| Presentation | 1 |

Compare your Framework v1 with the [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/README.md) (about 175 tests): what does it do that yours does not yet (an API client, contract tests, an app per worker)? You will add the API layer in Phase 5.

**Coming in Phase 6:** an AI can also drive a browser itself. Day 43 connects Playwright to AI assistants through Playwright MCP, and Day 44 uses Playwright Test Agents (planner, generator and healer) to turn a user story into tests and repair failing ones. Your Framework v1 is what they will plug into.

## 5. Quiz

<details><summary>1. What makes a framework "hybrid"?</summary>

It combines several approaches, typically POM, data-driven tests, reusable actions and API setup, sometimes with BDD.

</details>

<details><summary>2. An AI review suggests "move every locator into one locators.py file". Do you accept?</summary>

Usually not. Page objects already keep each page's locators next to the actions that use them, so a change to one page is fixed in one file. A single shared locator file grows into a long list nobody owns and separates locators from their meaning. Record the finding and your reason in the review table.

</details>

<details><summary>3. Where should credentials live?</summary>

In environment variables or a secrets store (a `.env` file excluded from Git on laptops, CI secrets in pipelines), never in code, config committed to the repository, logs or reports.

</details>

<details><summary>4. Why ask AI for findings instead of a rewrite?</summary>

Findings are easy to review and decide on one by one; a full rewrite hides changes and can introduce new bugs.

</details>

<details><summary>5. Name three kinds of file that must be in `.gitignore` in Framework v1, and why.</summary>

`.env` (passwords), saved storage-state files such as `auth/*.json` (live logins), and HAR files or reports with real data (tokens, personal data). Anyone who can read the repository could use them.

</details>

<details><summary>6. Why must Framework v1 pass with `-n 4 --count 3`, not just once?</summary>

One green run does not prove the tests are independent or stable. Running every test three times on four workers exposes shared data, order dependence and timing problems before they show up as random red builds.

</details>

## 6. Interview questions with model answers

<details><summary>1. Walk me through the framework you built.</summary>

"It is a hybrid Pytest framework using Playwright and the Page Object Model. Pages and components hold user-facing locators and actions; tests read like test cases, use fixtures from conftest and check with `expect`. Test data is in CSV and parametrised; logged-in tests start from a saved storage state; network mocks cover error and empty cases. Config comes from JSON per environment with `TEST_ENV`; secrets come from environment variables. It has smoke and regression markers, runs headless and in parallel across browsers, logs each run, and produces Allure reports with screenshots and Playwright traces on failure. After Day 53 add: it runs in GitHub Actions on every push." Keep it to about one minute, then offer details.

</details>

<details><summary>2. How did you use AI while building it?</summary>

To turn codegen recordings and manual cases into framework tests, to debug failures from error messages and traces, and to review code for naming, duplication, reliability and security. Every suggestion was reviewed; I fixed the valid findings and rejected others with reasons.

</details>

<details><summary>3. How do you keep secrets out of a test framework?</summary>

Environment variables or CI secrets, `.env` files in `.gitignore`, auth and HAR files ignored, no secrets in logs, reports or traces, and secret scanning in the repository.

</details>

## 7. Phase 4 recap

1. Codegen and AI write drafts fast; you run, read, break and own every test.
2. Errors, call logs, the Inspector and the trace viewer make failures quick to explain; flaky tests are fixed at the root.
3. Contexts, saved login and emulation cover many users, devices and places in one suite.
4. Network routing tests the cases real servers rarely give you; parallel runs keep the suite fast.
5. A hybrid framework combines POM, data, saved login, config per environment, evidence and reports: it is your strongest interview story.

> 🧭 **Industry skills modules for this point in the course:** [Module 2: BDD with pytest-bdd and Gherkin](../Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) and [Module 4: Playwright with TypeScript](../Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md). Both reuse the framework you just finished.
