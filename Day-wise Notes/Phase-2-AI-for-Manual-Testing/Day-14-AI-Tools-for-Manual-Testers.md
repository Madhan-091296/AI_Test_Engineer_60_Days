# Day 14: AI Tools for Manual Testers (Mini Project)

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you see the AI features built into the tools testers use at work (Jira, TestRail, Zephyr, Xray, Testim and similar), then you complete the Phase 2 mini project: a full manual test pack for one application, made with AI and checked with a review checklist. This mini project counts towards your grade (20%, together with Day 32).

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 30 min | AI features in test management and testing tools; choosing tools |
| Mini project | 120 min | Complete manual test pack for Sauce Demo |

**Learning objectives.** After today you can:

1. Describe the AI features in common test management and testing tools.
2. Judge when a built-in AI feature helps and what to check.
3. Produce a complete manual test pack end to end using AI with human review.

**Before you start.** Days 8 to 13 done.

## At work: where today's skill is used

> 🏢 **At work.** Your company's test management tool just switched on "AI-generated test cases". Your manager asks you to evaluate it: can the team trust it? You will judge it the way you judge any new tool: what does it do well, where does it invent things, and what must a human still check?

## 1. AI features in testing tools

> 💡 **In plain words:** a built-in AI feature is like a new intern who works very fast: it saves hours, but you review everything it hands in until it has earned your trust, and you keep reviewing the important things.

Vendors add and rename AI features often. Check each tool's current documentation before relying on a specific feature.

| Tool | Type | Typical AI features |
| --- | --- | --- |
| Jira (Atlassian Intelligence / Rovo) | Issue tracking | Summarise issues and comments, draft descriptions, find similar issues, natural-language search (JQL from plain English) |
| TestRail | Test management | AI test case generation from requirements, test case suggestions |
| Zephyr (Jira add-on) | Test management | Generate test cases from Jira stories |
| Xray (Jira add-on) | Test management | AI test case generation and test model suggestions |
| Testim, mabl, Functionize, testRigor | Low-code / AI test automation | Self-healing locators, tests from plain English, visual checks |
| Applitools | Visual testing | AI visual comparison that ignores small rendering noise |
| GitHub Copilot, Claude, ChatGPT, Gemini | General assistants | Everything from Days 8 to 13 |

### What to check before trusting a built-in AI feature

1. **Data:** where does your data go, and is the feature approved by your company?
2. **Quality:** run it on 3 stories you know well; compare with your own test cases.
3. **Control:** can you review and edit before anything is saved?
4. **Cost:** many AI features need a higher plan or extra credits.
5. **Lock-in:** can you export what it generates?

General-purpose assistants with your prompt library (Day 6) are often as good as built-in features, and work the same across all tools.

## 2. Mini project: complete manual test pack (120 min)

![Test pack deliverables](../images/d15-test-pack.svg)

Build a test pack for Sauce Demo (https://www.saucedemo.com) covering login, product list and sorting, cart, and checkout. Use AI for every stage, and review every output.

### Deliverables

| # | Deliverable | Source day |
| --- | --- | --- |
| 1 | Requirement analysis: rules (reverse-engineered from the app), ambiguities, 15 questions | Day 8 |
| 2 | Test scenarios: at least 40, grouped, mapped to features | Day 9 |
| 3 | Test cases: at least 40 detailed cases in Excel or CSV | Day 10 |
| 4 | Test data sheet for login and checkout | Day 11 |
| 5 | One exploratory session report | Day 12 |
| 6 | At least 5 bug reports in Jira (with `problem_user` or `error_user`) | Day 13 |
| 7 | One-page test plan, RTM and test summary report | Day 13 |
| 8 | AI usage log and review checklist (below) | Today |

### AI usage log

For each deliverable, record:

| Deliverable | AI tool and prompt used | Items generated | Kept | Edited | Deleted | Added by me | Time taken |
| --- | --- | --- | --- | --- | --- | --- | --- |

### Review checklist (attach completed)

- [ ] Every test case traces to a feature or rule.
- [ ] No invented rules, messages or limits remain.
- [ ] Boundary and negative cases exist for every input field.
- [ ] Expected results are specific and observable.
- [ ] Test cases are atomic and independent.
- [ ] Test data has one invalid field per invalid row.
- [ ] No real personal data anywhere.
- [ ] Bug reports reproduce from the report alone.
- [ ] Plan has measurable entry and exit criteria.
- [ ] Summary report numbers add up.

### Marking (out of 20)

| Area | Points |
| --- | --- |
| Coverage and quality of scenarios and test cases | 6 |
| Test data and exploratory report | 3 |
| Bug reports | 3 |
| Plan, RTM and summary | 3 |
| AI usage log and honest review | 3 |
| Presentation (5-minute walkthrough) | 2 |

## 3. Phase 2 quiz

These questions revise the whole phase. The graded **Phase 2 test** (20 questions, with an answer key) is in [Phase-2-Test.md](Phase-2-Test.md); the mini project above is its practical part.

<details><summary>1. An AI tool in your test management system generated 50 test cases from a story. What do you check before saving them?</summary>

That each one traces to a real rule in the story (no invented rules, limits or messages), that expected results are specific, that boundary and negative cases exist, that duplicates are removed, and that no confidential data was sent if the tool is not approved. Then compare with a few cases you wrote yourself.

</details>

<details><summary>2. What is the difference between a test scenario and a test case?</summary>

A scenario is one thing to test, in one line ("checkout with an expired card"). A test case gives the exact preconditions, steps, data and expected result needed to run that check the same way every time.

</details>

<details><summary>3. Why should every invalid row of test data have only one invalid field?</summary>

So a failure points to one cause. With two invalid fields you cannot tell which one the system rejected, or whether it checked both.

</details>

<details><summary>4. Your AI usage log shows AI generated 60 scenarios and you deleted 25. Is that a bad result?</summary>

No. Pruning is part of the work: the log shows where AI saved time and where review was needed, which is the honest measure of its value. A log with nothing deleted is more worrying: it suggests the review was skipped.

</details>

<details><summary>5. Name two things to check before trusting a built-in AI feature in a testing tool.</summary>

Any two of: where your data goes and whether the feature is approved; output quality on stories you know well; whether you can review and edit before saving; the cost; whether you can export what it generates.

</details>

<details><summary>6. What makes a bug report reproducible from the report alone?</summary>

Exact steps from a known starting point, the test data used, the environment and build, expected versus actual results, and evidence (screenshot, video or log). Someone who has never seen the bug can follow it and see the same failure.

</details>

## 4. Phase 2 recap

1. Review requirements first; questions are the tester's first deliverable.
2. Scenarios before test cases; prune AI's lists hard.
3. Test cases must be atomic, specific and traceable; AI output is a draft.
4. Data, exploratory sessions and bug reports all speed up with AI, with your review.
5. Track what AI saved and what you fixed: that is how you show its real value.

## 5. Interview questions with model answers

<details><summary>1. Which AI testing tools have you used?</summary>

Name what you actually used, with an example: "I used Claude with a prompt library to draft scenarios and test cases from Jira stories, Jira's AI to summarise long bug threads, and I evaluated TestRail's test generation on three stories: it saved time but invented two validation messages, so I kept reviewing everything."

</details>

<details><summary>2. How do you measure whether AI actually helps your testing?</summary>

I track time per deliverable with and without AI, and the keep, edit and delete rates of AI output, plus defects found. If the review time eats the saving, the task is not a good fit for AI.

</details>

<details><summary>3. Will AI replace manual testers?</summary>

It replaces repetitive writing, not judgement. Testers who use AI to draft and spend their time on analysis, exploration and risk will replace testers who do not. The tester's value moves to reviewing, deciding what matters and testing AI systems themselves.

</details>
