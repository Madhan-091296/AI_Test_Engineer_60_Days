# Day 60: Career and Interview Preparation

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

The last day turns your 59 days of work into a job. You will see the QA roles that exist in the AI era, build a resume and GitHub portfolio around your projects, practise the most common interview questions across the course, and finish with a mock interview, the final exam and certificates.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | AI-era QA roles, resume, GitHub portfolio, LinkedIn, interview process |
| Interview practice | 60 min | Question bank drills in pairs |
| Mock interview and final exam | 60 min | 15-minute mock interview each; final exam |
| Close | 15 min | Certificates, next steps |

**Learning objectives.** After today you can:

1. Describe the QA roles open to you and what each expects.
2. Write a resume that shows impact with numbers.
3. Present a GitHub portfolio that proves your skills.
4. Answer common interview questions across manual, automation and AI testing.
5. Handle coding and scenario rounds with confidence.

## At work: where today's skill is used

> 🏢 **At work.** Hiring managers spend about a minute on a resume and want proof, not lists of tools: a GitHub project, a result with a number, a clear story about a bug you found. Today you turn the 60 days into that proof, and practise the interview itself.

## 1. QA roles in the AI era

| Role | Focus | Key skills from this course |
| --- | --- | --- |
| QA engineer / test engineer | Manual and some automated testing | Phases 1 and 2, API testing, SQL |
| Automation engineer | UI and API automation, frameworks | Phases 3 to 5, CI/CD |
| SDET | Frameworks, tooling, CI, code quality | Phases 3 to 5, 8; strong Python |
| AI QA engineer / GenAI tester | Testing chatbots, RAG apps and agents | Phase 7: datasets, hallucinations, judges, evals, red teaming |
| AI evaluation engineer | Eval pipelines, metrics, judge calibration | Days 48 to 51, 53 |
| QA with AI tooling | Using AI to speed up every testing activity | Phases 2, 4 and 6 |

Job descriptions often list: Python, Selenium or Playwright, Pytest, API testing (Postman, Requests or REST Assured), SQL, Git and CI (GitHub Actions, Jenkins), Agile, and increasingly "experience testing LLM applications", "prompt engineering", "evals" and "RAG".

## 2. Resume

> 💡 **In plain words:** your resume is a film trailer, not the whole film: the best scenes (projects and results) in a few seconds, so the viewer wants to see more (call you for an interview).

**Structure (1 page for under 5 years' experience, 2 pages maximum):**

1. Name, location, email, phone, LinkedIn, GitHub link.
2. Summary (2 to 3 lines): role you want, core skills, one strong result.
3. Skills (grouped): Testing · Automation · API · AI testing · Tools · Languages.
4. Experience: role, company, dates, 3 to 5 bullets each.
5. Projects: your capstone and 1 or 2 others, with links.
6. Education and certifications.

**Bullet formula:** action verb + what + how + measurable result.

| Weak | Strong |
| --- | --- |
| Responsible for automation testing | Built a Playwright + Pytest framework with 45 tests running in GitHub Actions; parallel runs cut regression time from 40 to 9 minutes |
| Used AI for testing | Generated test cases from 30 user stories with an LLM-based tool and review checklist, reducing test design time by about 50% |
| Tested chatbot | Designed a 120-case golden dataset and Pytest eval gate for a RAG support bot; caught a prompt change that dropped accuracy from 93% to 71% before release |

Use real numbers from your capstone and labs. Never claim what you cannot explain in an interview. Keep it in plain text format that applicant tracking systems can read (no tables or images for key content).

### What job postings ask for, and where you learned it

Before the course was finalised, automation, SDET and AI QA job postings were reviewed (December 2026). Use this table to match a posting's words to your own evidence, and put the posting's words on your resume only when you can show the work.

| Postings ask for | Where you learned it | Evidence for your resume |
| --- | --- | --- |
| Python, Pytest | Days 15-17, 23 | your Framework v1 repository |
| Playwright (Python) | Days 19-32 | the ShopEasy framework: page objects, fixtures, parallel runs, reports |
| Playwright with TypeScript | [Module 4](../Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md) | the TypeScript port with three projects and CI |
| API testing: Postman, REST, contracts | Days 33-36 | Postman collection with Newman; API framework with JSON Schema |
| SQL, backend data validation | [Module 1](../Industry-Skills-Modules/Module-1-SQL-and-Database-Testing.md) | database checks that caught seeded bugs |
| BDD, Gherkin, Cucumber, pytest-bdd | Day 4, [Module 2](../Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) | feature files on top of your page objects |
| Performance testing: JMeter, Locust, k6 | Day 40, [Module 3](../Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md) | a load test with thresholds and a bottleneck analysis |
| Visual, mobile web, accessibility | Days 37-39 | visual baselines, device tests, axe scans |
| CI/CD: GitHub Actions, Jenkins; Docker; Git | Days 53-54 | your pipeline runs and pull requests |
| Agile, Jira, test plans, bug reports | Days 4, 13, 55-57 | sprint artefacts: plan, RTM, bug reports, summary report |
| LLM evaluation: golden datasets, LLM-as-judge, DeepEval, Ragas, promptfoo, LangSmith/Langfuse | Days 48-51 | an eval suite that fails the build on a worse prompt |
| Precision, recall, F1; bias; drift | [Module 5](../Industry-Skills-Modules/Module-5-Testing-AI-Classifiers-Metrics-Bias-and-Drift.md) | a classifier evaluation report with a slice finding |
| RAG and hallucination testing | Day 49 | hallucination-trap results and RAG metrics |
| Prompt injection, red teaming, OWASP LLM Top 10, guardrails | Days 7, 52, [Module 6](../Industry-Skills-Modules/Module-6-AI-Red-Teaming-and-the-OWASP-LLM-Top-10.md) | a red-team report with attack success rates |
| AI agents, MCP, tool use, agent testing | Days 41-47, 52 | your agent or MCP server with its tests |

Postings also often mention cloud device grids (BrowserStack, Sauce Labs, LambdaTest) and test management tools (TestRail, Zephyr, Xray). The course covers what they are and when to use them (Days 14 and 38); you learn the specific product in a day on the job.

## 3. GitHub portfolio and LinkedIn

> 💡 **In plain words:** your GitHub is your shop window: an employer can walk past, look in and see real work, which is much stronger than saying "I know Playwright".

**Pin 3 to 6 repositories:**

1. Capstone (best README, results, demo video or GIF).
2. Framework v1 (Day 32) or your API test suite (Day 35).
3. An AI testing project: RAG hallucination tests (Day 49) or eval suite (Day 51).
4. An agent or MCP project (Days 42 to 45).

**Every README:** what it is, why it matters, a diagram, how to run, results with numbers, what you learned, limitations. No secrets anywhere in history.

**LinkedIn:** headline with target role and key skills ("QA Automation Engineer | Playwright, Pytest, API | Testing LLM apps and AI agents"), an about section in the first person, featured links to your projects, and short posts about what you built and learned.

## 4. Interview process

![Interview rounds](../images/d45-interview-rounds.svg)

| Round | What they check | How to prepare |
| --- | --- | --- |
| Screening | Communication, basics, expectations | Two-minute introduction; salary range researched |
| Technical (testing) | Concepts, test design, scenarios | Days 1 to 14 quizzes; "how would you test X" practice |
| Technical (automation) | Framework, Selenium or Playwright, Pytest, API | Explain your framework; live coding of small scripts |
| Coding | Python logic | Strings, lists, dictionaries, loops (below) |
| AI testing | LLM basics, hallucinations, evals, agents | Phase 7 quizzes and interview questions |
| Managerial / HR | Teamwork, conflict, ownership | STAR stories |

**Aiming at a product company?** Their loops go deeper on four rounds: data-structures coding, system-scale test design, CS fundamentals and behavioural. The [Interview-Prep](../../Interview-Prep/README.md) track covers them with an 8-week plan: [41 coding problems with tests](../../Interview-Prep/coding/README.md), [12 test-design rounds](../../Interview-Prep/test-design/README.md), [CS fundamentals with SQL practice](../../Interview-Prep/cs-fundamentals/README.md) and [behavioural answers](../../Interview-Prep/behavioural/README.md).

**Your 2-minute introduction:** who you are, your experience, the skills relevant to this role, your best project with one result, and why this role.

## 5. Question bank

Every day's notes has interview questions with model answers. Revise those first. Below are the questions asked most often, with short answers.

### Manual testing

<details><summary>1. How would you test a pen / a lift / a login page?</summary>

Clarify requirements and users first, then cover functional, boundary and negative cases, usability, performance, security, compatibility and edge cases. For a login page: valid and invalid credentials (EP), length boundaries (BVA), lockout (state transition), empty fields, SQL injection, case sensitivity, remember me, logout and back button, session timeout, accessibility and HTTPS.

</details>

<details><summary>2. Severity vs priority, with examples.</summary>

Severity is technical impact, priority is business urgency. High/high: payment fails for all. High/low: crash in a rare admin report. Low/high: wrong logo on the home page. Low/low: typo in the help page.

</details>

<details><summary>3. What do you do when there are no requirements?</summary>

Explore the product, talk to developers and the product owner, compare with similar products, write my assumptions down and get them confirmed, and test by risk.

</details>

### Automation

<details><summary>4. Explain your framework.</summary>

Hybrid Pytest and Playwright framework with the Page Object Model; a small BasePage (no wait helpers: Playwright auto-waits and `expect` retries); a new customer per test created through the API; data-driven tests from CSV/JSON; config with environment overrides; secrets from environment variables; logging; HTML or Allure reports with screenshots and traces; smoke and regression markers; parallel runs; GitHub Actions on every PR and nightly.

</details>

<details><summary>5. How do you handle flaky tests?</summary>

Find the root cause (timing, shared data, order dependence, overlays, environment), fix it (explicit or auto waits, independent data, fresh contexts), prove it with repeated and random-order runs, and quarantine with a ticket only as a short-term measure.

</details>

<details><summary>6. Selenium vs Playwright?</summary>

Playwright: auto-waiting, retrying assertions, tracing, network mocking, fast parallel contexts. Selenium: mature, wide language and browser support, Grid. New web projects often choose Playwright; large existing suites stay on Selenium.

</details>

### API

<details><summary>7. What do you validate in an API test?</summary>

Status code, body values and types, schema, headers, response time, negative inputs, authentication and authorisation, business rules, and full CRUD flows.

</details>

### AI testing

<details><summary>8. How do you test an LLM-based chatbot?</summary>

A golden dataset covering categories by risk, including unanswerable, false-premise and adversarial cases; several runs per case; rule checks plus a calibrated LLM judge; metrics such as correctness, faithfulness, relevance, safety, latency and cost with thresholds; critical cases as hard gates; red teaming; evals in CI; production monitoring with tracing.

</details>

<details><summary>9. What is RAG, and how do you test it?</summary>

Retrieval-augmented generation: retrieve relevant document chunks, then generate an answer from them. Test retrieval with context precision and recall and generation with faithfulness and answer relevance; use hallucination traps and check citations.

</details>

<details><summary>10. How do you test an AI agent?</summary>

Task success on the real end state, tool selection and argument accuracy, trajectory vs a reference path, steps, latency and tokens, plus safety: guardrails, disallowed actions, and prompt injection through tool results.

</details>

<details><summary>11. How do you use AI in your daily testing?</summary>

Requirement analysis, scenario and test case drafts, test data, bug report drafts, log analysis, generating and reviewing automation code, all with a prompt library, data masking and full review. I track keep/edit/delete rates to measure the real benefit.

</details>

### Behavioural (answer with STAR)

<details><summary>12. Tell me about a time you found a critical bug late.</summary>

Situation, task, action (how you found it, how you reported it with evidence and impact, how you worked with the team on the go/no-go decision), result (what happened and what changed in the process afterwards).

</details>

<details><summary>13. Tell me about a disagreement with a developer.</summary>

Focus on facts and user impact, how you used evidence and the requirement, involved the product owner if needed, and kept the relationship positive.

</details>

## 6. Coding round practice

Write each in Python without help, then compare with a partner.

1. Reverse a string; check if it is a palindrome.
2. Count the frequency of each character in a string.
3. Find duplicates in a list.
4. Find the second largest number in a list.
5. Check if a list of prices is sorted ascending.
6. Read a CSV file and print rows where status is "FAIL".
7. Parse "Total: Rs 1,299.00" into the number 1299.0.
8. Validate a mobile number (10 digits, starts with 6 to 9).
9. Write a Pytest test with parametrize for a function `is_adult(age)`.
10. Write a Playwright snippet that logs in to ShopEasy and checks the header greets the user by name.

<details><summary>Sample answers for 2, 4 and 7</summary>

```python
from collections import Counter
print(Counter("regression"))          # 2: Counter({'r': 2, 'e': 2, 's': 2, 'g': 1, 'i': 1, 'o': 1, 'n': 1})

nums = [10, 40, 30, 40, 20]
print(sorted(set(nums))[-2])          # 4: 30 (set removes the duplicate 40)

text = "Total: Rs 1,299.00"
print(float(text.split("Rs")[1].replace(",", "")))   # 7: 1299.0 (float() handles the leading space)
```

</details>

## 7. Mock interview (15 minutes each)

In pairs or with the instructor:

1. Introduction (2 min).
2. Explain your capstone (3 min).
3. Two testing scenario questions (3 min).
4. One coding task (4 min).
5. Two AI testing questions (3 min).

Feedback: clarity, structure, technical accuracy, use of examples and numbers.

## 8. Final exam (10% of the grade)

The exam covers all 8 phases: 40 short-answer questions (60%) and a practical task (40%): write test scenarios for a feature, automate one of them, and design 5 eval cases for an AI feature in that product. The paper, with an answer key and a marking guide for the practical, is in [Final-Exam.md](Final-Exam.md).

Revise with: every day's quiz, the interview questions in each day's notes, and your own labs.

## 9. Next steps after the course

- Preparing for product companies: follow the 8-week plan in [Interview-Prep](../../Interview-Prep/README.md), one coding problem a day.
- Keep building: one small project a month (a new eval, an MCP server, an API suite for a public API).
- Contribute to open source testing tools or write about what you learn.
- Optional certifications: ISTQB Foundation (testing fundamentals), and vendor or AI testing certifications relevant to your target companies.
- Keep up with change: tool versions, model names and best practices move quickly. Revisit the official docs of the tools you use.

## 10. Course recap

1. Testing fundamentals never go away: risk, design techniques, clear bugs.
2. AI makes every testing activity faster when you prompt well and verify everything.
3. Automation is code: frameworks, waits, data, reports and CI.
4. AI systems need their own testing: datasets, hallucinations, judges, evals, agents and safety.
5. Your projects, numbers and clear explanations are what get you hired.
