# Glossary

Every technical word used in the course, in plain language, with the day that explains it properly.
Each day's notes also start with an **At work** story and have **In plain words** boxes with everyday comparisons.

Jump to: [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [J](#j) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) · [W](#w) · [X](#x)

## A

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Acceptance criteria** | The conditions a feature must meet for the customer to say "yes, that's what I wanted". | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |
| **Acceptance testing** | The final check, often by the customer or business, that the product does what they need. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **Accessibility (a11y)** | Making a product usable by everyone, including people with disabilities. "a11y" = a, 11 letters, y. | [Day 39](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-39-Accessibility-Testing.md) |
| **Accessible name** | What an element is called for a screen reader, e.g. the "Login" button. Playwright's get_by_role finds elements by role and accessible name. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
| **Actionability checks** | What Playwright checks before acting: the element is attached, visible, stable, enabled and not covered. | [Day 21](Phase-3-Python-and-Playwright-Foundations/Day-21-Auto-Waiting-and-Web-First-Assertions.md) |
| **Agent (AI agent)** | An AI that works towards a goal by itself: it decides a step, uses a tool, looks at the result and repeats. | [Day 42](Phase-6-Building-AI-Agents/Day-42-Agent-Fundamentals.md) |
| **Agile** | A way of building software in short cycles with frequent feedback, instead of one long plan. | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |
| **Allure** | A tool that turns test results into a readable dashboard with steps, screenshots and history. | [Day 31](Phase-4-Advanced-Playwright-and-AI/Day-31-Reporting-Configuration-and-Environments.md) |
| **API** | Application Programming Interface: the "waiter" that lets one program send orders to another and get answers back. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **API key** | A secret password a program uses to call a paid service. Anyone holding it can spend your money. | [Day 41](Phase-6-Building-AI-Agents/Day-41-LLM-APIs-and-Test-Generator-App.md) |
| **APIRequestContext** | Playwright's way to send API requests directly, without a browser. | [Day 34](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-34-API-Testing-with-Playwright.md) |
| **ARIA snapshot** | A page's accessibility tree written as text (roles and names); a test can compare it with what is expected. | [Day 39](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-39-Accessibility-Testing.md) |
| **Assertion** | The line in a test that checks the result, e.g. "the title must be Products". No assertion, no test. | [Day 19](Phase-3-Python-and-Playwright-Foundations/Day-19-Playwright-First-Steps.md) |
| **async / await** | In TypeScript, Playwright calls return a Promise; `await` waits for it to finish. Forgetting `await` is the most common TypeScript test bug. | [Module 4](Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md) |
| **Attack success rate (ASR)** | Attacks that got through divided by attacks tried. With a real LLM, run each attack several times, because it succeeds only sometimes. | [Module 6](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) |
| **Auto-waiting** | Playwright waits by itself until an element is ready before acting on it. | [Day 21](Phase-3-Python-and-Playwright-Foundations/Day-21-Auto-Waiting-and-Web-First-Assertions.md) |

## B

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Baseline (visual)** | The approved screenshot that later screenshots are compared with. | [Day 37](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-37-Visual-Regression-Testing.md) |
| **BDD (behaviour-driven development)** | Agreeing on concrete examples of behaviour with the business before building, then automating those examples as tests. | [Module 2](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) |
| **Bedrock (Amazon Bedrock)** | Amazon's service for using AI models, including Claude, inside a company's own AWS account. | [Day 47](Phase-6-Building-AI-Agents/Day-47-Amazon-Bedrock-and-Bedrock-Agents.md) |
| **Bias (AI)** | When an AI treats people or groups unfairly because of patterns in the data it learnt from. | [Day 7](Phase-1-Testing-Basics-and-AI-Foundations/Day-07-Responsible-AI-Use-in-QA.md) |
| **Bottleneck** | The narrowest part of a system under load: the requests that slow down first while others stay fast point to it. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Boundary value analysis (BVA)** | Testing at the edges of allowed ranges (e.g. 17, 18, 60, 61), where bugs hide most. | [Day 3](Phase-1-Testing-Basics-and-AI-Foundations/Day-03-Test-Design-Techniques.md) |
| **Branch (Git)** | A separate copy of the code where you can work without disturbing others. | [Day 53](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-53-Git-and-CI-CD.md) |
| **Bug / defect** | A mistake in the product that makes it behave differently from what is expected. | [Day 1](Phase-1-Testing-Basics-and-AI-Foundations/Day-01-Software-Testing-Fundamentals.md) |
| **Bug triage** | Meeting or process that decides which bugs to fix first, later or not at all. | [Day 13](Phase-2-AI-for-Manual-Testing/Day-13-Bug-Reporting-Triage-and-Test-Documentation.md) |

## C

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Calibration (judge)** | Checking that an AI judge's marks agree with human marks before trusting it. | [Day 50](Phase-7-Testing-AI-Systems-and-Evals/Day-50-LLM-as-a-Judge.md) |
| **Canary (in a prompt)** | A unique marker string hidden in a system prompt. If it ever appears in output, the prompt has leaked. | [Module 6](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) |
| **CI/CD** | Continuous Integration / Continuous Delivery: tests run automatically on every change, and approved changes ship automatically. | [Day 53](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-53-Git-and-CI-CD.md) |
| **Citation** | A reference in an AI answer pointing to the source document it used. | [Day 49](Phase-7-Testing-AI-Systems-and-Evals/Day-49-Hallucinations-and-RAG-Testing.md) |
| **Class / object** | A class is a blueprint; an object is one thing built from it. | [Day 17](Phase-3-Python-and-Playwright-Foundations/Day-17-Python-OOP-Modules-Exceptions-and-Files.md) |
| **Codegen** | Playwright's recorder: you click through the site and it writes the test code as a first draft. | [Day 25](Phase-4-Advanced-Playwright-and-AI/Day-25-Codegen-and-AI-Assisted-Test-Generation.md) |
| **Collection (Postman)** | A saved folder of API requests, in order, with their tests; it can be shared and run in one go. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Commit (Git)** | A saved snapshot of code changes, with a message saying what changed. | [Day 53](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-53-Git-and-CI-CD.md) |
| **conftest.py** | A Pytest file for shared fixtures that all tests in the folder can use. | [Day 23](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) |
| **Confusion matrix** | A table of what each item really was against what the model said; the diagonal is right, every other cell is a kind of mistake. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Context (browser)** | A private browser session with its own cookies and logins, like a separate user. | [Day 27](Phase-4-Advanced-Playwright-and-AI/Day-27-Browser-Contexts-Authentication-and-Roles.md) |
| **Context window** | How much text an AI can "keep in mind" at once; older text drops out when it is full. | [Day 5](Phase-1-Testing-Basics-and-AI-Foundations/Day-05-How-AI-and-LLMs-Work.md) |
| **Cookie** | A small note a website stores in your browser, e.g. to remember you are logged in. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
| **Core Web Vitals** | Google's user-focused speed measures, such as LCP (when the main content appears) and CLS (how much the page jumps). | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **Correlation (load testing)** | Taking a value from one response (a token, an id) and using it in the next request. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **CSS selector** | A short address used to find an element on a page, e.g. `#login-button`. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
| **CSV** | A plain text table where values are separated by commas; opens in Excel. | [Day 17](Phase-3-Python-and-Playwright-Foundations/Day-17-Python-OOP-Modules-Exceptions-and-Files.md) |

## D

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Data leakage** | When test data influenced the model (duplicates, or tuning on the test set), so its scores look better than they really are. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Data-driven testing** | Running the same test many times with different input data. | [Day 23](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) |
| **Data-quality check** | A query that returns the rows breaking a rule (orphans, duplicates, totals that do not add up); no rows means the rule holds. | [Module 1](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) |
| **Decision table** | A table of all combinations of conditions and the expected outcome for each. | [Day 3](Phase-1-Testing-Basics-and-AI-Foundations/Day-03-Test-Design-Techniques.md) |
| **Device cloud** | A service that rents real phones and browsers online so you can test on many devices. | [Day 38](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-38-Mobile-Web-and-Responsive-Testing.md) |
| **Docker / container** | A way to pack an app with everything it needs so it runs the same on any computer. | [Day 54](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-54-Docker-and-Test-Pipelines.md) |
| **Docker Compose** | A tool that starts several containers together, such as an app and its tests. | [Day 54](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-54-Docker-and-Test-Pipelines.md) |
| **DOM** | Document Object Model: the browser's live map of everything on a web page. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
| **Drift** | When real inputs (data drift) or the right answers (concept drift) change after a model was tested, so old scores no longer apply. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |

## E

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Edge case** | An unusual or extreme situation, e.g. an empty cart, 0, the last day of the month. | [Day 12](Phase-2-AI-for-Manual-Testing/Day-12-Negative-Edge-and-Exploratory-Testing.md) |
| **Embedding** | A list of numbers that represents the meaning of a text, so similar texts have similar numbers. | [Day 49](Phase-7-Testing-AI-Systems-and-Evals/Day-49-Hallucinations-and-RAG-Testing.md) |
| **Emulation** | Making a browser behave like a given device, place, language, time zone or network, e.g. an iPhone in Bengaluru. | [Day 28](Phase-4-Advanced-Playwright-and-AI/Day-28-Emulation-Devices-Location-and-Time.md) |
| **Endpoint** | One specific address of an API, e.g. `/orders/42`. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Equivalence partitioning (EP)** | Splitting inputs into groups that behave the same and testing one value from each. | [Day 3](Phase-1-Testing-Basics-and-AI-Foundations/Day-03-Test-Design-Techniques.md) |
| **Error guessing** | Using experience to guess where bugs usually are (empty fields, double clicks, special characters). | [Day 3](Phase-1-Testing-Basics-and-AI-Foundations/Day-03-Test-Design-Techniques.md) |
| **Eval** | An automated exam for AI quality: fixed questions, scored answers and a pass mark. | [Day 51](Phase-7-Testing-AI-Systems-and-Evals/Day-51-Eval-Tools-and-Regression-Evals.md) |
| **Exception** | An error the program raises when it cannot continue; it can be caught and handled. | [Day 17](Phase-3-Python-and-Playwright-Foundations/Day-17-Python-OOP-Modules-Exceptions-and-Files.md) |
| **Excessive agency** | An AI agent able to do more than its job needs, such as refunding someone else's order. OWASP LLM06. | [Module 6](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) |
| **Explicit wait** | Waiting on purpose for one condition (a URL, a network response, a spinner to disappear). Playwright needs it only in special cases, because it waits by itself. | [Day 21](Phase-3-Python-and-Playwright-Foundations/Day-21-Auto-Waiting-and-Web-First-Assertions.md) |
| **Exploratory testing** | Learning, designing and testing at the same time, guided by curiosity and notes. | [Day 12](Phase-2-AI-for-Manual-Testing/Day-12-Negative-Edge-and-Exploratory-Testing.md) |

## F

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **F1 score** | One number that is high only when both precision and recall are high: 2 × P × R / (P + R). | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Factory fixture** | A fixture that creates data in the application for one test and deletes it afterwards. | [Day 30](Phase-4-Advanced-Playwright-and-AI/Day-30-Test-Data-Parallel-and-Cross-Browser-Runs.md) |
| **Few-shot prompting** | Giving the AI a few finished examples before asking it to produce more. | [Day 6](Phase-1-Testing-Basics-and-AI-Foundations/Day-06-Prompt-Engineering-for-Testers.md) |
| **Fixture (Pytest)** | Setup and cleanup code that tests can ask for, like a stage crew. | [Day 23](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) |
| **Flaky test** | A test that sometimes passes and sometimes fails without any code change. | [Day 26](Phase-4-Advanced-Playwright-and-AI/Day-26-Debugging-and-Flaky-Tests.md) |
| **Foreign key** | A column that points to another table's primary key, linking rows: `orders.user_id` points to `users.id`. | [Module 1](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) |
| **Framework (test)** | An organised structure of folders, helpers and rules that makes tests easy to write and maintain. | [Day 24](Phase-3-Python-and-Playwright-Foundations/Day-24-Page-Object-Model-and-Framework-Design.md) |
| **Functional testing** | Testing what the system does (features, rules, results). | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |

## G

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Gherkin** | The plain-English format for BDD scenarios: Feature, Scenario, Given, When, Then. | [Module 2](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) |
| **Git / GitHub** | Git tracks every change to code; GitHub is a website that hosts Git projects and runs CI. | [Day 53](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-53-Git-and-CI-CD.md) |
| **GitHub Actions** | GitHub's built-in CI: workflows that run your tests automatically. | [Day 53](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-53-Git-and-CI-CD.md) |
| **Golden dataset** | A fixed set of questions with agreed correct answers, used to test an AI repeatedly. | [Day 48](Phase-7-Testing-AI-Systems-and-Evals/Day-48-Testing-AI-Applications.md) |
| **Grounding** | Whether every claim in an AI answer is supported by the source documents. | [Day 49](Phase-7-Testing-AI-Systems-and-Evals/Day-49-Hallucinations-and-RAG-Testing.md) |
| **Guardrails** | Checks around an AI that block unsafe inputs or outputs. | [Day 52](Phase-7-Testing-AI-Systems-and-Evals/Day-52-Testing-Agents-and-AI-Safety.md) |

## H

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Hallucination** | A confident but wrong or made-up answer from an AI. | [Day 5](Phase-1-Testing-Basics-and-AI-Foundations/Day-05-How-AI-and-LLMs-Work.md) |
| **HAR file** | A recording of a page's network requests and responses that tests can replay. | [Day 29](Phase-4-Advanced-Playwright-and-AI/Day-29-Network-Mocking-and-HAR.md) |
| **Headers (HTTP)** | Extra information sent with a request or response, e.g. format or login token. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Headless** | Running a browser without a visible window: faster, and how tests run in CI. | [Day 19](Phase-3-Python-and-Playwright-Foundations/Day-19-Playwright-First-Steps.md) |
| **Heuristic** | A rule of thumb that suggests what to test next. | [Day 12](Phase-2-AI-for-Manual-Testing/Day-12-Negative-Edge-and-Exploratory-Testing.md) |
| **HTML** | The language that describes the structure of a web page. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
| **HTTP methods** | The verbs of an API request: GET (read), POST (create), PUT/PATCH (update), DELETE (remove). | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Human-in-the-loop** | A person must approve before an automated or AI step continues. | [Day 45](Phase-6-Building-AI-Agents/Day-45-Multi-Agent-Systems.md) |
| **Hybrid test** | A test that uses the API and the UI together, for example API set-up and UI checks. | [Day 36](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-36-API-and-UI-Together.md) |

## I

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Idempotent** | Doing it twice has the same effect as doing it once, e.g. a safe retry of a payment. | [Day 42](Phase-6-Building-AI-Agents/Day-42-Agent-Fundamentals.md) |
| **iframe** | A web page shown inside another web page. | [Day 22](Phase-3-Python-and-Playwright-Foundations/Day-22-Tricky-Elements-Dialogs-Frames-Tabs-Files.md) |
| **Inspector (Playwright)** | A window that lets you step through a test, see what each locator matches and try new ones. | [Day 26](Phase-4-Advanced-Playwright-and-AI/Day-26-Debugging-and-Flaky-Tests.md) |
| **Integration testing** | Testing that separate parts work correctly together. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **Invariance test** | A behaviour test: a change that should not matter (capital letters, a greeting) must not change the model's answer. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |

## J

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Jailbreak** | Talking a model into breaking its rules with a clever story, role play or encoding. | [Day 52](Phase-7-Testing-AI-Systems-and-Evals/Day-52-Testing-Agents-and-AI-Safety.md) |
| **JMeter** | A widely used load-testing tool from Apache: test plans built in a GUI, run from the command line. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **JOIN** | SQL that combines rows of two tables on a shared column; LEFT JOIN keeps every row of the first table. | [Module 1](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) |
| **JSON** | A common text format for data: `{"name": "Asha", "age": 30}`. | [Day 17](Phase-3-Python-and-Playwright-Foundations/Day-17-Python-OOP-Modules-Exceptions-and-Files.md) |
| **JSON Schema** | A description of what a JSON response must look like, used to validate it. | [Day 35](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-35-API-Automation-Framework-Schemas-and-AI.md) |

## K

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **k6** | A load-testing tool with tests written in JavaScript and pass/fail thresholds built in. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Knowledge Base (Bedrock)** | A managed document search that an AI can answer from. | [Day 47](Phase-6-Building-AI-Agents/Day-47-Amazon-Bedrock-and-Bedrock-Agents.md) |

## L

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **LangChain** | A toolkit of building blocks for AI apps: prompts, models, document search, tools. | [Day 46](Phase-6-Building-AI-Agents/Day-46-LangChain-and-LangGraph.md) |
| **LangGraph** | A toolkit for multi-step AI workflows as flowcharts, with pauses for human approval. | [Day 46](Phase-6-Building-AI-Agents/Day-46-LangChain-and-LangGraph.md) |
| **Latency / response time** | How long something takes to respond. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **LLM** | Large Language Model: an AI trained on huge amounts of text that predicts the next words. | [Day 5](Phase-1-Testing-Basics-and-AI-Foundations/Day-05-How-AI-and-LLMs-Work.md) |
| **LLM-as-a-judge** | Using one AI, with a marking scheme, to score another AI's answers. | [Day 50](Phase-7-Testing-AI-Systems-and-Evals/Day-50-LLM-as-a-Judge.md) |
| **Load testing** | Checking how a system behaves with the expected number of users. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **Locator** | How a test finds an element on a page (by id, text, role, CSS or XPath). | [Day 20](Phase-3-Python-and-Playwright-Foundations/Day-20-Locators-in-Depth.md) |
| **Locust** | A load-testing tool where each kind of user is a Python class and each action a task. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |

## M

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Macro average** | The plain average of a metric over all classes, so a small class counts as much as a big one. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Marker (Pytest)** | A label on a test (e.g. smoke) so you can run groups of tests. | [Day 23](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) |
| **Masking (data)** | Hiding private details in real data while keeping it useful for testing. | [Day 11](Phase-2-AI-for-Manual-Testing/Day-11-Test-Data-Generation.md) |
| **MCP** | Model Context Protocol: a standard "plug" that lets AI assistants use tools and data sources. | [Day 43](Phase-6-Building-AI-Agents/Day-43-MCP-for-Testers.md) |
| **MCP Inspector** | A tool to see and try every tool an MCP server offers, by hand. | [Day 43](Phase-6-Building-AI-Agents/Day-43-MCP-for-Testers.md) |
| **Mocking** | Replacing a real dependency with a fake one that gives scripted answers. | [Day 29](Phase-4-Advanced-Playwright-and-AI/Day-29-Network-Mocking-and-HAR.md) |
| **Multi-agent system** | Several AI agents, each with one job, working together. | [Day 45](Phase-6-Building-AI-Agents/Day-45-Multi-Agent-Systems.md) |
| **Mutation testing** | Putting known bugs into a product to measure how many of them the tests catch. | [Day 57](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-57-Project-Sprint-3-CI-Bug-Hunt-and-Demo.md) |

## N

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Negative testing** | Checking the system correctly rejects wrong or unexpected input. | [Day 12](Phase-2-AI-for-Manual-Testing/Day-12-Negative-Edge-and-Exploratory-Testing.md) |
| **Network interception** | Catching a page's requests in a test to block them, answer them or change them (page.route). | [Day 29](Phase-4-Advanced-Playwright-and-AI/Day-29-Network-Mocking-and-HAR.md) |
| **Newman** | Postman's command-line runner: runs a collection in CI and produces reports. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Non-deterministic** | Can give different outputs for the same input, as AI does. | [Day 48](Phase-7-Testing-AI-Systems-and-Evals/Day-48-Testing-AI-Applications.md) |
| **Non-functional testing** | Testing how well the system works: speed, security, usability, accessibility. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |

## O

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **OpenAPI / Swagger** | A file describing every endpoint of an API, what to send and what comes back. | [Day 35](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-35-API-Automation-Framework-Schemas-and-AI.md) |
| **Over-refusal** | A guardrail or model refusing normal, harmless requests. It is a failure, not extra safety. | [Module 6](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) |
| **OWASP Top 10** | A well-known list of the ten most important web security risks. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **OWASP Top 10 for LLM Applications** | The industry checklist of the ten main risks in AI apps, from prompt injection (LLM01) to unbounded consumption (LLM10). | [Module 6](Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) |

## P

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **P95** | 95% of requests were faster than this; shows the slow experiences an average hides. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **Page Object Model (POM)** | One class per page that hides its locators, so tests read like user actions. | [Day 24](Phase-3-Python-and-Playwright-Foundations/Day-24-Page-Object-Model-and-Framework-Design.md) |
| **Parallel testing** | Running many tests at the same time to finish sooner. | [Day 30](Phase-4-Advanced-Playwright-and-AI/Day-30-Test-Data-Parallel-and-Cross-Browser-Runs.md) |
| **Parametrize** | Pytest feature to run one test with many sets of data. | [Day 23](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) |
| **Percentile (P95)** | P95 = 95 of every 100 requests were faster than this. Shows the slow tail that an average hides. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Performance budget** | An agreed limit, such as "the page loads in under 3 seconds", that fails the build when broken. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **Playwright** | A modern browser automation tool from Microsoft: auto-waiting, recording, tracing, network control, API testing and fast parallel runs. | [Day 19](Phase-3-Python-and-Playwright-Foundations/Day-19-Playwright-First-Steps.md) |
| **Playwright Test** | Playwright's own test runner for TypeScript and JavaScript, with fixtures, projects, parallel runs and an HTML report built in. | [Module 4](Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md) |
| **Postman** | An app for sending API requests without code, saving them in collections, adding test scripts and sharing them with the team. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Precision** | When the model says 'yes', how often it is right: TP / (TP + FP). Low precision means false alarms. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Primary key** | The column that identifies each row of a table, never repeated, such as `users.id`. | [Module 1](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) |
| **Priority** | How soon a bug should be fixed. | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |
| **Prompt** | The instructions and information you give an AI. | [Day 6](Phase-1-Testing-Basics-and-AI-Foundations/Day-06-Prompt-Engineering-for-Testers.md) |
| **Prompt injection** | Hidden or malicious text that tries to make an AI ignore its rules. | [Day 52](Phase-7-Testing-AI-Systems-and-Evals/Day-52-Testing-Agents-and-AI-Safety.md) |
| **PSI (Population Stability Index)** | A number for how far two distributions have moved apart; above 0.2 usually means significant drift. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Pydantic** | A Python library that checks data has the right shape and types. | [Day 41](Phase-6-Building-AI-Agents/Day-41-LLM-APIs-and-Test-Generator-App.md) |
| **Pytest** | The most popular Python testing framework. | [Day 23](Phase-3-Python-and-Playwright-Foundations/Day-23-Pytest-with-Playwright.md) |

## R

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **RAG** | Retrieval-Augmented Generation: the AI looks up your documents first, then answers from them. | [Day 49](Phase-7-Testing-AI-Systems-and-Evals/Day-49-Hallucinations-and-RAG-Testing.md) |
| **Recall** | Of all the real cases, how many the model caught: TP / (TP + FN). Low recall means misses. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Red teaming** | Attacking your own system on purpose to find weaknesses before real attackers do. | [Day 52](Phase-7-Testing-AI-Systems-and-Evals/Day-52-Testing-Agents-and-AI-Safety.md) |
| **Regression testing** | Re-checking that existing features still work after a change. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **Requirement** | A statement of what the product must do or how well. | [Day 8](Phase-2-AI-for-Manual-Testing/Day-08-Requirement-Analysis-with-AI.md) |
| **Responsive design** | A page layout that adapts to screen width, e.g. one column on phones and two on desktops. | [Day 38](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-38-Mobile-Web-and-Responsive-Testing.md) |
| **Retesting** | Checking that a specific fixed bug is really fixed. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **Retriever** | The part of a RAG system that finds the most relevant documents for a question. | [Day 46](Phase-6-Building-AI-Agents/Day-46-LangChain-and-LangGraph.md) |
| **RTM** | Requirements Traceability Matrix: links each requirement to the tests that cover it. | [Day 13](Phase-2-AI-for-Manual-Testing/Day-13-Bug-Reporting-Triage-and-Test-Documentation.md) |
| **Rubric** | A marking scheme that defines exactly what each score means. | [Day 50](Phase-7-Testing-AI-Systems-and-Evals/Day-50-LLM-as-a-Judge.md) |

## S

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Sanity testing** | A quick, focused check of one area after a small change. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **Scenario Outline** | A Gherkin scenario that runs once for each row of its Examples table. | [Module 2](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) |
| **Schema** | The expected structure of data: which fields, which types. | [Day 35](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-35-API-Automation-Framework-Schemas-and-AI.md) |
| **Scrum** | A popular Agile method with sprints, a product owner, a scrum master and daily stand-ups. | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |
| **SDK** | Software Development Kit: a ready-made library for calling a service from your code. | [Day 41](Phase-6-Building-AI-Agents/Day-41-LLM-APIs-and-Test-Generator-App.md) |
| **SDLC** | Software Development Life Cycle: the stages of building software from idea to maintenance. | [Day 1](Phase-1-Testing-Basics-and-AI-Foundations/Day-01-Software-Testing-Fundamentals.md) |
| **Self-healing** | Automatically repairing a broken locator in a test; must be reviewed by a person. | [Day 44](Phase-6-Building-AI-Agents/Day-44-Browser-Agents-and-Plain-English-Tests.md) |
| **Severity** | How badly a bug affects the product or users. | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |
| **ShopEasy** | The practice web shop of the real-time project: products, cart, coupons, checkout, orders, an admin area and a REST API, running on your own computer. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
| **SLA (service level agreement)** | Agreed targets, such as 'P95 under 800 ms and under 1% errors at 500 users'. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Slice (evaluation)** | A group of test data (a language, a region) measured on its own, to find bias the overall score hides. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Smoke testing** | A quick check that the most basic features work before deeper testing. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **Soak testing** | Running a system under load for a long time to find slow leaks and wear. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **Sprint** | A fixed period (usually 2 weeks) in which a Scrum team builds and delivers a set of work. | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |
| **SQL** | The language used to ask questions of a database: SELECT ... FROM ... WHERE ... | [Module 1](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md); more practice in [Interview prep](../Interview-Prep/cs-fundamentals/README.md) |
| **Stack trace** | The error report showing the chain of code calls that led to a crash. | [Day 26](Phase-4-Advanced-Playwright-and-AI/Day-26-Debugging-and-Flaky-Tests.md) |
| **Stale element** | A page element a test found earlier that has since been replaced on the page. Playwright locators avoid it by searching again every time. | [Day 21](Phase-3-Python-and-Playwright-Foundations/Day-21-Auto-Waiting-and-Web-First-Assertions.md) |
| **State transition testing** | Testing allowed and forbidden moves between states (e.g. order: placed → shipped). | [Day 3](Phase-1-Testing-Basics-and-AI-Foundations/Day-03-Test-Design-Techniques.md) |
| **Status code** | The number an API returns to say how a request went: 2xx OK, 4xx your mistake, 5xx server's mistake. | [Day 33](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-33-API-Fundamentals-and-Postman.md) |
| **Step definition** | The code a Gherkin step runs, matched to the step by its text. | [Module 2](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) |
| **STLC** | Software Testing Life Cycle: the stages of testing from requirement analysis to test closure. | [Day 1](Phase-1-Testing-Basics-and-AI-Foundations/Day-01-Software-Testing-Fundamentals.md) |
| **Storage state** | Saved cookies and local storage of a logged-in browser, used to start tests already logged in. | [Day 27](Phase-4-Advanced-Playwright-and-AI/Day-27-Browser-Contexts-Authentication-and-Roles.md) |
| **Stress testing** | Pushing a system beyond normal load until it breaks, to see how it fails. | [Day 40](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-40-Performance-and-Security-Checks.md) |
| **Strict mode** | Playwright's rule that an action's locator must match exactly one element, so it never clicks the wrong one. | [Day 20](Phase-3-Python-and-Playwright-Foundations/Day-20-Locators-in-Depth.md) |
| **Strict xfail** | A pytest test marked 'expected to fail' for a known bug; with strict=True it fails as soon as the bug is fixed, so the marker is removed. | [Module 5](Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) |
| **Structured output** | Asking an AI to answer in a fixed format (like JSON) so a program can read it. | [Day 41](Phase-6-Building-AI-Agents/Day-41-LLM-APIs-and-Test-Generator-App.md) |
| **Synthetic data** | Realistic but fake data created for testing. | [Day 11](Phase-2-AI-for-Manual-Testing/Day-11-Test-Data-Generation.md) |

## T

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Temperature** | A setting that controls how random or creative an AI's answers are. | [Day 5](Phase-1-Testing-Basics-and-AI-Foundations/Day-05-How-AI-and-LLMs-Work.md) |
| **Test case** | Exact steps, data and expected result to check one thing. | [Day 10](Phase-2-AI-for-Manual-Testing/Day-10-Test-Case-Writing-with-AI.md) |
| **Test data builder** | A function that makes valid test data with sensible defaults, so a test changes only what it is about. | [Day 30](Phase-4-Advanced-Playwright-and-AI/Day-30-Test-Data-Parallel-and-Cross-Browser-Runs.md) |
| **Test plan** | The document for one project's testing: scope, approach, people, schedule, risks. | [Day 13](Phase-2-AI-for-Manual-Testing/Day-13-Bug-Reporting-Triage-and-Test-Documentation.md) |
| **Test scenario** | A one-line description of something to test, e.g. "Pay with an expired card". | [Day 9](Phase-2-AI-for-Manual-Testing/Day-09-Test-Scenario-Generation.md) |
| **Test strategy** | The organisation's overall approach to testing, used across projects. | [Day 13](Phase-2-AI-for-Manual-Testing/Day-13-Bug-Reporting-Triage-and-Test-Documentation.md) |
| **Test summary report** | A short report at the end of testing: what was tested, results, bugs, risks and a release recommendation. | [Day 57](Phase-8-CICD-Real-Time-Project-Capstone-and-Career/Day-57-Project-Sprint-3-CI-Bug-Hunt-and-Demo.md) |
| **Think time** | The pause a real user makes between actions; load tests need it to be realistic. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Three amigos** | Business, development and testing agreeing on examples before a story is built. | [Module 2](Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) |
| **Threshold** | The minimum score needed to pass, e.g. 90% of eval answers correct. | [Day 51](Phase-7-Testing-AI-Systems-and-Evals/Day-51-Eval-Tools-and-Regression-Evals.md) |
| **Throughput** | How many requests a system handles per second. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Token** | A piece of a word; AI models read, write and charge by tokens. | [Day 5](Phase-1-Testing-Basics-and-AI-Foundations/Day-05-How-AI-and-LLMs-Work.md) |
| **Tool (AI)** | A function an AI agent can ask your program to run, e.g. "open page" or "search results". | [Day 42](Phase-6-Building-AI-Agents/Day-42-Agent-Fundamentals.md) |
| **Trace viewer** | Playwright's tool to replay a test step by step, with page snapshots, network and console. | [Day 26](Phase-4-Advanced-Playwright-and-AI/Day-26-Debugging-and-Flaky-Tests.md) |
| **Tracing (AI)** | Recording every step an AI app took (prompts, tool calls, answers) to debug it. | [Day 51](Phase-7-Testing-AI-Systems-and-Evals/Day-51-Eval-Tools-and-Regression-Evals.md) |
| **Transaction (database)** | A group of database changes that all happen or none do. | [Module 1](Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) |
| **TypeScript** | JavaScript with types: labels that let the editor catch mistakes before the code runs. | [Module 4](Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md) |

## U

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Unit testing** | Testing the smallest pieces of code on their own. | [Day 2](Phase-1-Testing-Basics-and-AI-Foundations/Day-02-Testing-Types-and-Levels.md) |
| **User story** | A short requirement from the user's view: "As a ..., I want ..., so that ...". | [Day 4](Phase-1-Testing-Basics-and-AI-Foundations/Day-04-Bug-Life-Cycle-and-Agile.md) |

## V

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Virtual user (VU)** | One simulated person in a load test, running a script in a loop with think time. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |
| **Visual testing** | Comparing screenshots with approved ones to find visual changes. | [Day 37](Phase-5-API-Visual-Mobile-Accessibility-Performance/Day-37-Visual-Regression-Testing.md) |

## W

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **Web-first assertion** | An expect() check that keeps retrying until it is true or times out, instead of checking once. | [Day 21](Phase-3-Python-and-Playwright-Foundations/Day-21-Auto-Waiting-and-Web-First-Assertions.md) |
| **Workload model** | The plan of a load test: which journeys, in which mix, how many users and how much think time. | [Module 3](Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) |

## X

| Word | In plain words | Learn it on |
| --- | --- | --- |
| **XPath** | A way to find elements by describing their path through the page structure. | [Day 18](Phase-3-Python-and-Playwright-Foundations/Day-18-Web-Fundamentals-HTML-DOM-and-DevTools.md) |
