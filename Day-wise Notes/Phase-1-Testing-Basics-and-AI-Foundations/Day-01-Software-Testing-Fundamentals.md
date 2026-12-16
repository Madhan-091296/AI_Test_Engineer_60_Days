# Day 1: Software Testing Fundamentals

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you learn what testing is, where it fits in a software project, and who does what in a QA team. By the end you will have studied a real web app and written a list of what could go wrong in it, which is the first skill every tester needs.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | What testing is, why it matters, SDLC, STLC, QA roles |
| Hands-on lab | 90 min | Explore Sauce Demo and list 25 risks |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Define software testing and explain why it matters, with real examples of failures.
2. Explain the difference between an error, a defect and a failure.
3. Name the phases of the SDLC and the STLC, and say where testing happens in each.
4. Explain the difference between QA, QC and testing.
5. Describe the roles of manual tester, QA engineer, test engineer and SDET.

**Before you start.** A laptop with Chrome. No coding is needed today.

## At work: where today's skill is used

> 🏢 **At work.** You join a food-delivery app team on Monday. On Thursday a new "pay with wallet" button goes live. Before it does, the team asks you one question: *is it safe to release?* Developers checked that their own code runs. Your job is different: think like thousands of real customers (a phone with 2% battery, a wallet with exactly enough money, two taps in a row) and find what breaks before customers do. Today is about that mindset.

## 1. What testing is and why it matters

> 💡 **In plain words:** testing is a test drive before you buy the car. You do not only check that it starts; you try the brakes, the reverse gear, the rain wipers and the horn, because the buyer will use all of them.

Software testing is checking that software does what it should, and finding where it does not, before users do. Testing gives the team information: what works, what is broken, and how risky it is to release.

Testing cannot prove software has no bugs. It can only show that bugs exist, and reduce the risk that serious ones reach users.

### Why it matters

| Reason | Example |
| --- | --- |
| Money | A pricing bug that gives a 90% discount instead of 10% loses revenue on every order |
| Safety | Medical device and car software failures can injure people |
| Reputation | A banking app that shows a customer someone else's balance loses trust overnight |
| Legal | Leaking personal data breaks laws such as India's DPDP Act or Europe's GDPR |
| Cost of fixing | A bug found in requirements costs far less to fix than the same bug found in production |

### Error, defect, failure

![Error leads to defect leads to failure](../images/d01-error-defect-failure.svg)

> 💡 **In plain words:** a cook misreads the recipe (**error**, a human mistake), so the dish has salt instead of sugar (**defect**, the mistake now sits in the product), and the customer spits out the dessert (**failure**, the mistake is seen in use).

These three words describe a chain of events:

- **Error (mistake):** a human action that is wrong. A developer types `>` instead of `>=`.
- **Defect (bug, fault):** the flaw that the error leaves in the code or document. The age check rejects users who are exactly 18.
- **Failure:** what the user sees when the defect runs. An 18-year-old cannot register.

A defect that never runs never causes a failure, which is why some bugs stay hidden for years.

### Seven testing principles

![Seven testing principles](../images/d01-seven-principles.svg)

> 💡 **In plain words:** testing is like a doctor's check-up. It can find illness, but a clean check-up does not prove you are perfectly healthy; that is the first principle, "testing shows the presence of defects, not their absence".

1. Testing shows the presence of defects, not their absence.
2. Exhaustive testing is impossible: you cannot test every input, so you choose wisely (Day 3).
3. Early testing saves time and money ("shift left").
4. Defects cluster together: a few modules usually hold most of the bugs.
5. The pesticide paradox: the same tests run again and again stop finding new bugs, so update them.
6. Testing depends on context: a game and a payment system need different testing.
7. Absence of errors is a fallacy: bug-free software that does not meet the user's need is still a failure.

## 2. SDLC and STLC

### SDLC (Software Development Life Cycle)

![SDLC phases](../images/d01-sdlc.svg)

> 💡 **In plain words:** the SDLC is how a house gets built: plan, design, build, inspect, hand over the keys, then maintain it. The STLC is the inspector's own plan inside that project.

The SDLC is the set of phases a team follows to build software.

| Phase | What happens | Tester's role |
| --- | --- | --- |
| Requirements | Business needs are captured as documents or user stories | Review requirements, find gaps and ambiguities |
| Design | Architecture and screens are designed | Review designs, start planning tests |
| Development | Code is written | Write test cases, prepare test data |
| Testing | The build is tested | Run tests, report bugs, retest fixes |
| Deployment | Release to users | Smoke test in production |
| Maintenance | Fixes and enhancements | Regression testing |

Common SDLC models:

- **Waterfall:** each phase finishes before the next starts. Testing happens late, so bugs are found late.
- **V-Model:** every development phase has a matching test phase (requirements match acceptance tests, design matches integration tests).
- **Agile:** work is done in short cycles (sprints) of 1 to 4 weeks, and testing happens inside each sprint. Most companies use Agile today (Day 4).

### STLC (Software Testing Life Cycle)

![STLC cycle](../images/d01-stlc.svg)

The STLC is the set of phases inside testing itself.

1. **Requirement analysis:** understand what to test, list questions.
2. **Test planning:** scope, approach, tools, schedule, risks, who does what.
3. **Test case design:** write test scenarios, test cases and test data.
4. **Test environment setup:** servers, test accounts, devices, browsers.
5. **Test execution:** run the tests, log defects, retest fixes.
6. **Test closure:** test summary report, lessons learned.

Each phase has **entry criteria** (what must be true to start, for example "requirements signed off") and **exit criteria** (what must be true to finish, for example "no open critical bugs, 95% of tests passed").

## 3. QA, QC and testing, and the roles in a team

| Term | Focus | Example |
| --- | --- | --- |
| Quality Assurance (QA) | The process: preventing defects | Defining a code review checklist, setting test standards |
| Quality Control (QC) | The product: finding defects | Reviewing a release before it ships |
| Testing | An activity inside QC | Running test cases on the login page |

In job titles, "QA" is used loosely for all three.

Two more words you will hear in interviews:

- **Verification**: "are we building the product **right**?" Checking work products against their specification: reviewing requirements, designs and code. It can happen before any software runs.
- **Validation**: "are we building the **right product**?" Checking the working software against what users actually need, usually by testing it.

Reviewing a requirement document is verification; running the checkout on a phone the way a customer would is validation. You need both.

| Role | Main work | Coding |
| --- | --- | --- |
| Manual tester | Writes and runs test cases by hand, exploratory testing, bug reports | Little or none |
| QA engineer or test engineer | Manual and automated testing, test planning | Some |
| SDET (Software Development Engineer in Test) | Builds test frameworks, automation, CI pipelines | Strong |
| AI test engineer | All of the above, plus using AI to test faster and testing AI features | Moderate to strong |

This course takes you from the first row to the last.

## 4. Hands-on lab: what could go wrong? (90 min)

You explore a real e-commerce demo site and list the risks: things that could break and would hurt users or the business. This is how experienced testers start on any new product.

**App:** https://www.saucedemo.com (user `standard_user`, password `secret_sauce`).

### Step 1: Explore (25 min)

Use the app as a customer would. Log in, sort products, add items to the cart, remove them, check out, log out. Then try the other users listed on the login page (such as `locked_out_user`, `problem_user`, `performance_glitch_user`, `error_user` and `visual_user`; all use the same password) and note what is different for each.

### Step 2: Map the features (15 min)

List every feature you found in a table:

| Feature | Screens | What it does |
| --- | --- | --- |
| Login | Login page | Checks username and password, shows errors |
| Product list | Inventory page | Shows 6 products, sorting by name and price |
| ... | ... | ... |

### Step 3: List risks (35 min)

For each feature, ask: what could go wrong, and how bad would it be? Write at least 25 risks.

| # | Feature | What could go wrong | Impact (High/Medium/Low) |
| --- | --- | --- | --- |
| 1 | Login | Correct password rejected | High |
| 2 | Login | Locked user can log in | High |
| 3 | Sort | Price sort puts $7.99 after $49.99 | Medium |
| 4 | Cart | Cart count does not match items in cart | High |
| 5 | Checkout | Order total ignores tax | High |

Prompts to help you think: wrong data, missing data, slow pages, wrong images, double clicks, back button, refresh in the middle of checkout, very long names, mobile screen size.

### Step 4: Compare (15 min)

Pair with another learner. Merge your lists. Mark the risks only one of you found: this shows why different testers find different bugs.

## 5. Assignment (due before Day 2)

1. Finish your risk list to at least 30 risks, with impact for each.
2. Write down 3 real bugs you found with `problem_user` (what you did, what you expected, what happened).
3. Write one paragraph: which STLC phase did today's lab belong to, and why?

Submit as `day01/risks.md` in your GitHub folder (or a document if you do not have GitHub yet).

## 6. Quiz

<details><summary>1. A developer writes the wrong formula; the app shows the wrong total to a user. Name the error, the defect and the failure.</summary>

Error: writing the wrong formula. Defect: the wrong formula in the code. Failure: the user sees the wrong total.

</details>

<details><summary>2. Why is exhaustive testing impossible?</summary>

The number of input combinations, paths and environments is too large. Even one text field allows billions of values. Testers choose a smart subset using test design techniques.

</details>

<details><summary>3. What is the pesticide paradox?</summary>

Running the same tests repeatedly stops finding new bugs, the way pests become immune to the same pesticide. Tests must be reviewed and updated.

</details>

<details><summary>4. List the six STLC phases in order.</summary>

Requirement analysis, test planning, test case design, test environment setup, test execution, test closure.

</details>

<details><summary>5. What is the difference between QA and QC?</summary>

QA is process-focused and prevents defects. QC is product-focused and finds defects.

</details>

<details><summary>6. Give one example of entry criteria and one of exit criteria for test execution.</summary>

Entry: the build is deployed to the test environment and smoke tests pass. Exit: all planned tests run, and no critical or high bugs are open.

</details>

<details><summary>7. What does "shift left" mean?</summary>

Moving testing earlier in the life cycle, for example reviewing requirements before code is written, so defects are found when they are cheapest to fix.

</details>

<details><summary>8. How is an SDET different from a manual tester?</summary>

An SDET writes code: automation frameworks, test tools and pipelines. A manual tester mainly designs and runs tests by hand.

</details>

## 7. Interview questions with model answers

<details><summary>1. What is software testing, and why is it needed?</summary>

Testing is evaluating software to find defects and check it meets requirements. It is needed because defects cost money, damage reputation and can cause harm, and they are much cheaper to fix early. Testing gives the team the information to decide whether to release.

</details>

<details><summary>2. Explain SDLC vs STLC.</summary>

SDLC covers the whole software life cycle, from requirements to maintenance. STLC is the testing part of it: requirement analysis, planning, design, environment setup, execution and closure. STLC runs inside the SDLC, and in Agile it repeats every sprint.

</details>

<details><summary>3. What are the seven principles of testing?</summary>

Testing shows presence of defects; exhaustive testing is impossible; early testing; defect clustering; pesticide paradox; testing is context dependent; absence-of-errors fallacy. Give one example for any principle you name.

</details>

<details><summary>4. If you join a project with no documentation, how do you start testing?</summary>

Explore the app to understand its features, talk to developers and product owners, map the features, list risks by impact, and start with the highest-risk areas. Write down what I learn so it becomes the first documentation.

</details>

<details><summary>5. What is the difference between verification and validation?</summary>

Verification asks "are we building the product right?" (reviews of documents, design and code against the spec). Validation asks "are we building the right product?" (testing the working software against user needs).

</details>

## 8. Recap

1. Testing finds defects and reduces risk; it cannot prove the absence of bugs.
2. An error by a person creates a defect in the product, which causes a failure for the user.
3. The STLC has six phases, each with entry and exit criteria.
4. QA prevents defects, QC finds them, and testing is an activity inside QC.
5. Good testers start by understanding the product and its risks, which is what you did today.
