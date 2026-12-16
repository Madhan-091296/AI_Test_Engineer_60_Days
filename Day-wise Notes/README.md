# AI Test Engineer Course (60 Days): Syllabus and Day-wise Notes

Manual testing and automation testing with AI tools, from basics to pro, plus testing AI systems themselves, with **Playwright** for all UI, API, visual, mobile, accessibility and performance testing, and a **real-time project** you test like a member of a QA team.

This is the expanded 60-day version of the course. The original, shorter 45-day course lives in the separate **AI_Test_ Engineer** projects; this version splits the Playwright days so each concept gets its own day, with worked examples and labs that run against ShopEasy, the course's own practice shop.

| | |
| --- | --- |
| **Duration** | 60 days, 2 to 3 hours per day (concepts, a hands-on lab, recap and assignment) |
| **Audience** | Beginners and working testers. No coding is needed for Phases 1 and 2; Python is taught from Day 15 |
| **Outcome** | Every learner builds a Playwright framework, API and quality checks, AI agents, an eval suite, a team project sprint and a capstone, and can test web applications and AI systems in a real job |
| **Practice application** | [ShopEasy](../Real-Time-Project/README.md): a complete web shop with a database and a REST API that runs on your own computer, with 7 deliberate bugs you can switch on |
| **Lab answers** | Every lab from Day 20 onwards has a runnable answer in [Real-Time-Project/course-labs](../Real-Time-Project/course-labs/), checked against ShopEasy; the industry modules' labs are in [Real-Time-Project/industry-labs](../Real-Time-Project/industry-labs/) |
| **Industry skills modules** | Six extra days on skills that job postings ask for: SQL, BDD, load testing, Playwright with TypeScript, AI classifier metrics, and AI red teaming ([details](#industry-skills-modules)) |
| **Companion material** | [Real-time project](../Real-Time-Project/README.md), [phase-wise demos](../Phase-wise%20Demos/README.md), the [AI QA Copilot](../AI-QA-Copilot-Project/README.md), [interview prep](../Interview-Prep/README.md) |

## What changed from the 45-day version

| Area | 45 days | 60 days |
| --- | --- | --- |
| Python | 2 days | 3 days (basics; collections and functions; OOP, modules and files) |
| Playwright foundations | 4 days | 7 days: web fundamentals, first steps, locators, waiting, tricky elements, Pytest, page objects |
| Advanced Playwright | 5 days | 8 days: emulation, test data and parallel runs, and reporting each get their own day |
| API, visual, mobile, a11y, performance | 4 days | 8 days: Postman, Playwright API, API framework, API + UI, and one day each for visual, mobile, accessibility, performance and security |
| CI/CD and project | 1 day CI/CD | 2 days (Git and CI/CD; Docker and pipelines) plus a 3-day team sprint on ShopEasy |
| Practice app | Public demo sites | ShopEasy (always available, resettable, with an API, a database and seeded bugs); public sites for extra practice |

## Course map

| Phase | Days | Focus | Number of days |
| --- | --- | --- | --- |
| 1 | 1-7 | Testing Basics and AI Foundations | 7 |
| 2 | 8-14 | AI for Manual Testing | 7 |
| 3 | 15-24 | Python and Playwright Foundations | 10 |
| 4 | 25-32 | Advanced Playwright and AI-Assisted Automation | 8 |
| 5 | 33-40 | API, Visual, Mobile, Accessibility and Performance Testing with Playwright | 8 |
| 6 | 41-47 | Building AI Agents | 7 |
| 7 | 48-52 | Testing AI Systems and Evals | 5 |
| 8 | 53-60 | CI/CD, Real-Time Project, Capstone and Career | 8 |

Total: 60 days, plus 6 [industry skills modules](#industry-skills-modules) (66 teaching days when all are taken).

> Tool versions and model names change. Run each lab yourself once before teaching it.

## Industry skills modules

Job postings for automation testers, SDETs and AI QA engineers were reviewed (December 2026) and compared with the course. The skills below appeared often but were only mentioned, not taught, in the 60 days, so each now has a full day with a lab that runs against ShopEasy. Teach each one after the day shown, or give them as self-study.

| Module | Take after | What you learn | Lab | Why (what postings ask for) |
| --- | --- | --- | --- | --- |
| 1 | Day 36 | [SQL and Database Testing](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md): SELECT, WHERE, GROUP BY, HAVING, JOINs, subqueries, NULL, transactions; checking the database after API and UI actions; data-quality checks | 15 practice queries; 22 automated database checks that catch 2 seeded bugs | "Validate backend data with complex SQL queries" |
| 2 | Day 32 | [BDD with pytest-bdd and Gherkin](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md): three amigos, Gherkin, declarative scenarios, outlines, data tables, tags; steps on top of page objects; Cucumber and Behave equivalents | 14 Playwright scenarios in three feature files | "BDD with Cucumber/Gherkin", "pytest-bdd" |
| 3 | Day 40 | [Load Testing with Locust, JMeter and k6](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md): workload models, think time, correlation, thresholds as exit codes, load, stress and spike shapes, finding the bottleneck | The same load test in Locust, JMeter (non-GUI, HTML report) and k6 | "Performance testing with JMeter, Locust or k6" |
| 4 | Day 32 | [Playwright with TypeScript](Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md): the TypeScript you need, `async`/`await`, Python ↔ TypeScript translation, Playwright Test config, fixtures, projects, `webServer`, CI | 23 tests in Chromium, Firefox and a Pixel 7 | "Playwright with TypeScript" (the most common Playwright stack in postings) |
| 5 | Day 48 | [Testing AI Classifiers: Precision, Recall, F1, Bias and Drift](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md): confusion matrix, choosing metrics by risk, slices and bias, thresholds, data splits and leakage, drift and PSI | Quality gates, behaviour tests and a drift monitor for a ticket router | "Evaluation metrics such as F1, precision and recall", "bias and fairness", "drift" |
| 6 | Day 52 | [AI Red Teaming and the OWASP LLM Top 10](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md): all ten OWASP LLM risks, guardrail layers, controls and over-refusal, attack success rate, promptfoo, Garak, PyRIT | 16 attacks × 2 modes on an AI support agent with tools; the same checks in promptfoo | "Prompt injection, jailbreak and tool-misuse testing", "red teaming with promptfoo, Garak or PyRIT" |

Skills the postings asked for that the 60 days already teach in depth: Python, Pytest, Playwright, API testing with Postman and code, page objects, CI/CD with GitHub Actions and Jenkins, Docker, Git, Agile and Jira, LLM evaluation with DeepEval, Ragas, promptfoo and LangSmith/Langfuse, LLM-as-a-judge, RAG and hallucination testing, agents and MCP.

## How each day is organised

1. **Day at a glance:** timing, learning objectives, what you need before you start.
2. **At work:** a short real-job story showing where that day's skill is used.
3. **Concepts:** the theory with examples; **In plain words** boxes explain hard ideas with everyday comparisons.
4. **Hands-on lab:** step by step, with working code; from Day 20, a complete answer that runs against ShopEasy, plus the real mistakes made while writing it and what they teach.
5. **Assignment**, **quiz** with hidden answers, **interview questions** with model answers, and a **recap**.

Every unfamiliar word is explained in the [Glossary](Glossary.md) (200 terms, each linked to the day or module that teaches it). Diagrams are in [images](images/).

## Day-wise syllabus

Click a topic to open that day's full notes.

### Phase 1: Testing Basics and AI Foundations (Days 1-7)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 1 | [Software Testing Fundamentals](Phase-1-Testing-Basics-and-AI-Foundations/Day-01-Software-Testing-Fundamentals.md) | What testing is and why it matters; error, defect, failure; 7 principles; SDLC and STLC; QA roles | Explore Sauce Demo and list 25+ risks by impact |
| 2 | [Testing Types and Levels](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) | Test levels and the pyramid; functional vs non-functional; smoke, sanity, regression, retesting; black/white/grey box | Classify 20 real scenarios by level and type |
| 3 | [Test Design Techniques](Phase-1-Testing-Basics-and-AI-Foundations/Day-03-Test-Design-Techniques.md) | Equivalence partitioning, boundary values, decision tables, state transitions, error guessing | Design tests by hand for a login form and a hotel booking form |
| 4 | [Bug Life Cycle and Agile](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) | Bug life cycle; severity vs priority; good bug reports; Scrum roles and events; user stories and Gherkin | Raise 5 real bugs in Jira and peer-review them |
| 5 | [How AI and LLMs Work (Tester View)](Phase-1-Testing-Basics-and-AI-Foundations/Day-05-How-AI-and-LLMs-Work.md) | How LLMs produce text; tokens and context window; why answers vary; hallucination; AI strengths and limits | Ask three AI tools the same testing questions and score the answers |
| 6 | [Prompt Engineering for Testers](Phase-1-Testing-Basics-and-AI-Foundations/Day-06-Prompt-Engineering-for-Testers.md) | Prompt pattern RCTFC; few-shot and step-by-step prompting; templates; iterating on prompts | Build and test a personal library of 10 QA prompts |
| 7 | [Responsible AI Use in QA](Phase-1-Testing-Basics-and-AI-Foundations/Day-07-Responsible-AI-Use-in-QA.md) | Data privacy and masking; verifying AI output; bias; prompt injection basics | Phase 1 test: written test + practical |

### Phase 2: AI for Manual Testing (Days 8-14)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 8 | [Requirement Analysis with AI](Phase-2-AI-for-Manual-Testing/Day-08-Requirement-Analysis-with-AI.md) | Testable requirements; ambiguity patterns; AI-assisted requirement review without invented rules | Turn a vague requirement into a prioritised question list |
| 9 | [Test Scenario Generation](Phase-2-AI-for-Manual-Testing/Day-09-Test-Scenario-Generation.md) | Scenarios vs test cases; sources of scenarios; AI generation; pruning; coverage matrix | Checkout scenarios: AI list vs human list, then merge |
| 10 | [Test Case Writing with AI](Phase-2-AI-for-Manual-Testing/Day-10-Test-Case-Writing-with-AI.md) | Anatomy of a test case; writing rules; AI output as CSV/Excel; review checklist; traceability | 30 reviewed test cases for a payment module in Excel |
| 11 | [Test Data Generation](Phase-2-AI-for-Manual-Testing/Day-11-Test-Data-Generation.md) | Data categories; synthetic vs masked data; diverse AI-generated data; validating data with formulas | Datasets with edge cases for 3 forms |
| 12 | [Negative, Edge and Exploratory Testing with AI](Phase-2-AI-for-Manual-Testing/Day-12-Negative-Edge-and-Exploratory-Testing.md) | Negative and edge testing; charters and session-based exploratory testing; SFDIPOT; AI attack ideas | One 45-minute AI-assisted exploratory session with notes |
| 13 | [Bug Reporting, Triage and Test Documentation with AI](Phase-2-AI-for-Manual-Testing/Day-13-Bug-Reporting-Triage-and-Test-Documentation.md) | Notes to bug reports with AI; severity suggestions; duplicates; log summaries; triage; test plan, RTM, metrics, summary report | Improve poor bug reports, summarise a stack trace, review an AI test plan, build an RTM and summary |
| 14 | [AI Tools for Manual Testers (Mini Project)](Phase-2-AI-for-Manual-Testing/Day-14-AI-Tools-for-Manual-Testers.md) | AI features in Jira, TestRail, Zephyr, Xray, Testim; judging built-in AI tools | Mini project: complete manual test pack for Sauce Demo with an AI usage log |

### Phase 3: Python and Playwright Foundations (Days 15-24)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 15 | [Python Basics: Variables, Strings, Conditions and Loops](Phase-3-Python-and-Playwright-Foundations/Day-15-Python-Basics-Variables-Strings-Conditions-Loops.md) | Setup, variables and types, numbers, strings and slicing, f-strings, input, conditions, loops, reading errors, AI as a tutor | Boundary values, price-order check, mobile-number validation, result summary |
| 16 | [Python Collections and Functions](Phase-3-Python-and-Playwright-Foundations/Day-16-Python-Collections-and-Functions.md) | Lists, comprehensions, tuples, sets, dictionaries, nested API-style data, built-ins, functions, defaults, callbacks and lambda | Check a ShopEasy order's totals; expected vs actual products with sets; a validators module |
| 17 | [Python OOP, Modules, Exceptions and Files](Phase-3-Python-and-Playwright-Foundations/Day-17-Python-OOP-Modules-Exceptions-and-Files.md) | Classes, inheritance, dataclasses, modules, virtual environments and pip, exceptions, pathlib, CSV, JSON and Excel, `with` blocks | A `Cart` class with ShopEasy's rules; a CSV/JSON/Excel test-data reader |
| 18 | [Web Fundamentals: HTML, the DOM, DevTools and Selectors](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) | How the web works, ShopEasy set-up, HTML and the DOM, DevTools (Elements, Console, Network, Application), CSS, XPath, roles and accessible names, locator strategy | 20 ShopEasy locators; its API calls and session cookie in DevTools; locators vs AI |
| 19 | [Playwright First Steps](Phase-3-Python-and-Playwright-Foundations/Day-19-Playwright-First-Steps.md) | How Playwright works, browser/context/page, setup, first scripts, user-facing locators, actions, reading values, `expect`, screenshots | Five scripts on ShopEasy: login, invalid logins, search and add to cart, the cart page |
| 20 | [Locators in Depth](Phase-3-Python-and-Playwright-Foundations/Day-20-Locators-in-Depth.md) | Every `get_by_*` locator and option, CSS and XPath, filters, chaining, positions, `and_`/`or_`, lists, strict mode, the locator picker | A 35-locator harness on ShopEasy, all PASS |
| 21 | [Auto-Waiting and Web-First Assertions](Phase-3-Python-and-Playwright-Foundations/Day-21-Auto-Waiting-and-Web-First-Assertions.md) | Actionability checks, web-first assertions, `expect` vs `assert`, timeouts, waiting on purpose, anti-patterns | Six timing experiments on ShopEasy, including a deliberately slow API |
| 22 | [Tricky Elements: Dropdowns, Dialogs, Frames, Tabs and Files](Phase-3-Python-and-Playwright-Foundations/Day-22-Tricky-Elements-Dialogs-Frames-Tabs-Files.md) | Dropdowns, checkboxes and radios, conditional fields, JavaScript and HTML dialogs, frames, tabs, `<details>`, keyboard and mouse, uploads and downloads | Ten tricky-element tasks on ShopEasy |
| 23 | [Pytest with Playwright](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) | Pytest discovery, fixtures, conftest.py, pytest-playwright fixtures and options, parametrize, markers, HTML reports with screenshots | A 15-test ShopEasy suite in three browsers |
| 24 | [Page Object Model and Framework Design](Phase-3-Python-and-Playwright-Foundations/Day-24-Page-Object-Model-and-Framework-Design.md) | Playwright page objects, components, a small BasePage, framework layers, config, logging, data-driven tests | The ShopEasy framework skeleton (12 tests); Phase 3 review |

### Phase 4: Advanced Playwright and AI-Assisted Automation (Days 25-32)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 25 | [Codegen and AI-Assisted Test Generation](Phase-4-Advanced-Playwright-and-AI/Day-25-Codegen-and-AI-Assisted-Test-Generation.md) | Codegen in depth, AI coding assistants, framework context in prompts, Playwright-specific AI flaws, recording to framework test | 10 ShopEasy checkout test cases with codegen and AI |
| 26 | [Debugging and Flaky Tests with the Trace Viewer and AI](Phase-4-Advanced-Playwright-and-AI/Day-26-Debugging-and-Flaky-Tests.md) | Failure triage, errors and call logs, Inspector, trace viewer, video, JavaScript errors, flaky causes, AI-assisted debugging | Fix 5 broken ShopEasy tests; report bugs found in bugs mode |
| 27 | [Browser Contexts, Authentication and Roles](Phase-4-Advanced-Playwright-and-AI/Day-27-Browser-Contexts-Authentication-and-Roles.md) | Contexts and multiple users, context options, storage state, logging in through the API, roles, rules for login files | Saved admin login, API-logged-in customers, two users, customer and admin together |
| 28 | [Emulation: Devices, Location, Language and Time](Phase-4-Advanced-Playwright-and-AI/Day-28-Emulation-Devices-Location-and-Time.md) | Devices, language, time zone, location, permissions, dark mode, offline, HTTP auth, the clock API | Five emulation tests on ShopEasy; an emulation pack on practice sites |
| 29 | [Network Mocking and HAR Replay](Phase-4-Advanced-Playwright-and-AI/Day-29-Network-Mocking-and-HAR.md) | Listening to traffic, `route` to block, mock and modify, what to mock, waiting for calls, HAR record and replay | Nine network tests on ShopEasy's product API |
| 30 | [Test Data, Parallel and Cross-Browser Runs](Phase-4-Advanced-Playwright-and-AI/Day-30-Test-Data-Parallel-and-Cross-Browser-Runs.md) | Seed vs per-test data, builders and factory fixtures, why resets break parallel runs, pytest-xdist, several browsers | Make the framework parallel-safe: 39.9 s serial → 8.7 s with 4 workers |
| 31 | [Reporting, Configuration and Environments](Phase-4-Advanced-Playwright-and-AI/Day-31-Reporting-Configuration-and-Environments.md) | Environments, settings order, secrets and `.env`, Allure steps and attachments, HTML and JUnit reports, CI-ready defaults | Environments, secrets and Allure added to the framework |
| 32 | [Framework v1 Mini Project and AI Code Review](Phase-4-Advanced-Playwright-and-AI/Day-32-Framework-v1-Mini-Project-and-AI-Code-Review.md) | Framework types, the Framework v1 checklist, AI code review | Mini project: Framework v1 for ShopEasy; Phase 4 assessment |

### Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright (Days 33-40)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 33 | [API Fundamentals and Postman](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) | REST, methods, status codes, headers, auth, what to test, the Network tab, Postman collections, environments, tests, runner, Newman | ShopEasy's API in Postman: import the OpenAPI file, run the course collection, your own tests, Newman |
| 34 | [API Testing with Playwright](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-34-API-Testing-with-Playwright.md) | `APIRequestContext`, sending requests, reading responses, tokens, `page.request`, Postman vs code | Twelve API tests on ShopEasy |
| 35 | [API Automation Framework, Schemas and AI](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-35-API-Automation-Framework-Schemas-and-AI.md) | API client, fixtures with clean-up, JSON Schema contracts, error contracts, tests by business rule, OpenAPI, AI test generation | An API layer for ShopEasy's cart and orders; AI tests from the OpenAPI file |
| 36 | [API and UI Together](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-36-API-and-UI-Together.md) | Five API + UI patterns, `page.request` and shared cookies, checking the page's own calls, end-to-end journeys | Five hybrid tests on ShopEasy; study the framework's journeys |
| 37 | [Visual Regression Testing](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-37-Visual-Regression-Testing.md) | Visual testing approaches, stable screenshots, masks, comparing in Python, tolerance, baselines, AI visual review | Visual tests for ShopEasy's login page, a product card and the cart summary |
| 38 | [Mobile Web and Responsive Testing](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-38-Mobile-Web-and-Responsive-Testing.md) | Kinds of mobile apps, device emulation, touch, responsive breakpoints, tap targets, limits of emulation, device clouds | Eleven mobile and responsive tests on ShopEasy |
| 39 | [Accessibility Testing](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-39-Accessibility-Testing.md) | WCAG and POUR, axe-core scans, keyboard and focus, ARIA snapshots, live regions, manual checks | Twelve accessibility tests on ShopEasy |
| 40 | [Performance and Security Checks](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) | Web Vitals, budgets, slow networks, load testing in one minute, OWASP Top 10, security checks with Playwright | Five performance budgets and six security checks on ShopEasy; Phase 5 review |

### Phase 6: Building AI Agents (Days 41-47)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 41 | [LLM APIs and a Test Generator App](Phase-6-Building-AI-Agents/Day-41-LLM-APIs-and-Test-Generator-App.md) | LLM APIs, keys, messages, structured output, tool calling, cost and rate limits | Streamlit app: requirement in, test cases out as Excel |
| 42 | [Agent Fundamentals and Your First Testing Agent](Phase-6-Building-AI-Agents/Day-42-Agent-Fundamentals.md) | The agent loop; tools; memory; stop conditions; guardrails; agentic vs scripted testing; tool development (contracts, safe actions, one definition for Claude, MCP, Bedrock and LangChain, tool tests and evals) | A Python agent that explores a site with Playwright and proposes test cases; two production-quality tools with 33 tests |
| 43 | [MCP (Model Context Protocol) for Testers](Phase-6-Building-AI-Agents/Day-43-MCP-for-Testers.md) | MCP hosts, clients and servers; Playwright MCP; security; testing servers with the MCP Inspector | Drive a browser in plain English; build and inspect a test-runner MCP server |
| 44 | [Browser Agents and Plain-English Tests](Phase-6-Building-AI-Agents/Day-44-Browser-Agents-and-Plain-English-Tests.md) | Plain-English test runners; browser agents; self-healing locators; Playwright Test Agents (planner, generator, healer) from a user story | Run English test cases end to end; add a verified self-healing locator; story → plan → tests → healing with Playwright Test Agents |
| 45 | [Multi-Agent Systems and Agent Frameworks](Phase-6-Building-AI-Agents/Day-45-Multi-Agent-Systems.md) | Multi-agent patterns; frameworks overview; human approval; guardrails; cost and latency | Planner → approval → executor → reporter regression pipeline |
| 46 | [LangChain and LangGraph](Phase-6-Building-AI-Agents/Day-46-LangChain-and-LangGraph.md) | LangChain blocks, LCEL, structured output, retrievers and RAG, tools and agents; LangGraph state, edges, checkpointers, interrupts | LCEL chains, RAG, a tool agent and a LangGraph workflow with human approval; offline tests with fake models |
| 47 | [Amazon Bedrock and Bedrock Agents](Phase-6-Building-AI-Agents/Day-47-Amazon-Bedrock-and-Bedrock-Agents.md) | Amazon Bedrock, Converse API, Anthropic SDK on Bedrock, Knowledge Bases, Guardrails, Bedrock Agents, AgentCore | Converse tool loop; create, invoke, trace and clean up a Bedrock Agent; Phase 6 review |

### Phase 7: Testing AI Systems and Evals (Days 48-52)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 48 | [Testing AI Applications](Phase-7-Testing-AI-Systems-and-Evals/Day-48-Testing-AI-Applications.md) | Why LLM output varies; how test strategy changes; golden datasets; metrics for chatbots, RAG apps and agents | Build a 30-case golden dataset for a support chatbot and score a bot |
| 49 | [Hallucinations and RAG Testing](Phase-7-Testing-AI-Systems-and-Evals/Day-49-Hallucinations-and-RAG-Testing.md) | Hallucination types and causes; detection; grounding and citations; RAG metrics; embeddings and Chroma | Build a small RAG bot, seed hallucination traps, measure how often it falls for them |
| 50 | [LLM-as-a-Judge](Phase-7-Testing-AI-Systems-and-Evals/Day-50-LLM-as-a-Judge.md) | Rubrics; scoring vs pairwise; judge prompts; judge biases; calibration against human labels | Build a judge and measure agreement with your own ratings |
| 51 | [Eval Tools and Regression Evals](Phase-7-Testing-AI-Systems-and-Evals/Day-51-Eval-Tools-and-Regression-Evals.md) | DeepEval, Ragas, promptfoo, LangSmith, Langfuse; metrics and thresholds; evals in Pytest; end-to-end evaluation of an AI app through its UI and API | An eval suite that fails the build on a worse prompt; an automated API + UI eval of a chat app with layered scoring |
| 52 | [Testing Agents and AI Safety](Phase-7-Testing-AI-Systems-and-Evals/Day-52-Testing-Agents-and-AI-Safety.md) | Agent metrics and trajectories; prompt injection; jailbreaks; red teaming; bias; PII leakage; guardrail testing | Red-team the bot and the pipeline; findings report; Phase 7 review |

### Phase 8: CI/CD, Real-Time Project, Capstone and Career (Days 53-60)

| Day | Topic | What you learn | Hands-on lab |
| --- | --- | --- | --- |
| 53 | [Git and CI/CD](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-53-Git-and-CI-CD.md) | Git workflow, branches and pull requests, CI/CD, GitHub Actions, secrets, artifacts, Jenkins | The real-time project on GitHub; ShopEasy's pipeline; a red, then green, pull request |
| 54 | [Docker and Test Pipelines](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-54-Docker-and-Test-Pipelines.md) | Images and containers, the Playwright image, a Dockerfile for ShopEasy's tests, Docker Compose, pipeline design, flaky-test policy, Kubernetes and cloud | Build and run the test image; app and tests in two containers; a bug-hunt job |
| 55 | [Project Sprint 1: Plan and Set Up](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-55-Project-Sprint-1-Plan-and-Set-Up.md) | Sprint goal, team roles, requirements review, risk ranking, test plan, exploratory charters | Plan the ShopEasy 1.0 sprint; explore it in bugs mode; board, repository and CI |
| 56 | [Project Sprint 2: Build the Tests](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-56-Project-Sprint-2-Build-the-Tests.md) | Turning requirements into tests at the right level, framework conventions, pull-request reviews, traceability | At least 10 new reviewed tests from a 15-card backlog |
| 57 | [Project Sprint 3: CI, Bug Hunt and Demo](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-57-Project-Sprint-3-CI-Bug-Hunt-and-Demo.md) | Stabilising a suite, mutation testing with seeded bugs, test summary reports, demos, retrospectives | Bug-hunt analysis, test summary report, demo to the product owner |
| 58 | [Capstone Build](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-58-Capstone-Build.md) | Capstone options: AI-assisted framework, plain-English agent, or test generator with evals | Full day of guided capstone work |
| 59 | [Capstone Finish and Presentations](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-59-Capstone-Presentations.md) | Presenting technical work: story, demo, metrics, limitations; peer review | Capstone presentations |
| 60 | [Career and Interview Preparation](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-60-Career-and-Interview-Preparation.md) | AI-era QA roles; resume and GitHub portfolio; interview rounds and question bank; the product-company track ([Interview-Prep](../Interview-Prep/README.md)) | Mock interview, final exam and certificates |

### Industry skills modules (6 extra days)

| Module | Topic | Take after |
| --- | --- | --- |
| 1 | [SQL and Database Testing](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) | Day 36 |
| 2 | [BDD with pytest-bdd and Gherkin](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) | Day 32 |
| 3 | [Load Testing with Locust, JMeter and k6](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) | Day 40 |
| 4 | [Playwright with TypeScript](Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md) | Day 32 |
| 5 | [Testing AI Classifiers: Precision, Recall, F1, Bias and Drift](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) | Day 48 |
| 6 | [AI Red Teaming and the OWASP LLM Top 10](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) | Day 52 |

## Practice applications

| App | Where | Used for |
| --- | --- | --- |
| ShopEasy | Your computer: `python -m shopeasy_app` in `Real-Time-Project/shopeasy-app` | Every lab from Day 18; the project sprint; the capstone |
| Sauce Demo, The Internet, Restful Booker, JSONPlaceholder, Playwright demo app | Public websites | Extra practice in the phase-wise demos |
| ShopEasy support bot | Built into the Phase 7 demo | RAG, hallucination and eval labs |

## Assessment plan

| Component | Details | Weight |
| --- | --- | --- |
| Daily work | Short quiz and assignment | 10% |
| Phase tests | End of Phases 1 to 7: papers with answer keys for [Phase 1](Phase-1-Testing-Basics-and-AI-Foundations/Phase-1-Test.md), [2](Phase-2-AI-for-Manual-Testing/Phase-2-Test.md), [3](Phase-3-Python-and-Playwright-Foundations/Phase-3-Test.md), [6](Phase-6-Building-AI-Agents/Phase-6-Test.md) and [7](Phase-7-Testing-AI-Systems-and-Evals/Phase-7-Test.md); Phase 4 is assessed by the Framework v1 presentation (Day 32) and Phase 5 by the review quiz on Day 40 | 25% |
| Mini projects | Day 14 manual test pack, Day 32 Framework v1 | 20% |
| Project sprint | Days 55 to 57, in teams | 15% |
| Capstone | Days 58 and 59 | 20% |
| Final exam and interview | Day 60 ([Final-Exam.md](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Final-Exam.md)) | 10% |

## Teaching notes

- The phase-wise demos still use the 45-day numbering in their READMEs: Phase 3 demo ↔ Days 15-24, Phase 4 demo ↔ Days 25-32, Phase 5 demo ↔ Days 33-40, Phase 6 demo ↔ Days 41-47, Phase 7 demo ↔ Days 48-52, Phase 8 demo ↔ Days 53-60.
- Start ShopEasy with `--reset` before each lab; switch on bugs mode only when a lab says so.
- Before teaching, run each lab's answer in [course-labs](../Real-Time-Project/course-labs/) and [industry-labs](../Real-Time-Project/industry-labs/) once on your machine. The Docker steps of Day 54 and the GitHub Actions pipeline of Day 53 were written but not run on the machine where the course was built.
- Keep API keys out of code (environment variables or `ant auth login`) from the first API lab; use an AWS sandbox for Day 47.
