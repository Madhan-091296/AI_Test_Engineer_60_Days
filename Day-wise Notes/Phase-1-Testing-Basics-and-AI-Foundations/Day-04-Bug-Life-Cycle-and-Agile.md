# Day 4: Bug Life Cycle and Agile

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

A bug you cannot explain clearly will not get fixed. Today you learn how a defect moves from "found" to "closed", how to write a bug report a developer can act on, and how testing works inside an Agile Scrum team. You will raise 5 real bugs in Jira.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Defect life cycle, severity vs priority, bug reports, Scrum, user stories, acceptance criteria |
| Hands-on lab | 90 min | Set up Jira and raise 5 bugs found on Sauce Demo |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Draw the defect life cycle and explain each status.
2. Assign severity and priority correctly, including the tricky combinations.
3. Write a clear, reproducible bug report.
4. Explain Scrum roles, events and artifacts, and where the tester fits.
5. Write user stories with testable acceptance criteria.

**Before you start.** A free Jira account: https://www.atlassian.com/software/jira/free (create a "Scrum" project).

## At work: where today's skill is used

> 🏢 **At work.** You find that the "Download statement" button on a banking site shows a blank PDF for some users. In a busy sprint, a bug report with "it doesn't work" gets ignored. A report with clear steps, the exact account type, a screenshot and "affects all premium users" gets fixed today. You will also join a daily stand-up where you have 60 seconds to say what is blocking you.

## 1. The defect life cycle

![Bug life cycle](../images/d04-bug-life-cycle.svg)

> 💡 **In plain words:** a bug's life is like a parcel's tracking status: New → Assigned → Fixed → Retest → Closed (or Reopened if the fix did not work). Everybody can see where it is and who holds it.

```
New -> Assigned -> Open -> Fixed -> Ready for retest -> Retest -> Verified -> Closed
                                                           |
                                                           +--fails--> Reopened -> Assigned ...
New -> Rejected / Duplicate / Deferred / Not a bug
```

| Status | Meaning | Who sets it |
| --- | --- | --- |
| New | Bug logged, not yet reviewed | Tester |
| Assigned | Given to a developer | Lead or manager |
| Open | Developer is analysing or fixing | Developer |
| Fixed | Code change done | Developer |
| Ready for retest | Fix deployed to the test environment | Developer or DevOps |
| Retest | Tester is checking the fix | Tester |
| Verified / Closed | Fix confirmed | Tester |
| Reopened | Fix did not work | Tester |
| Rejected / Not a bug | Behaviour is correct as designed | Developer or lead |
| Duplicate | Same bug already logged | Lead |
| Deferred | Real bug, fixed in a later release | Product owner |

Status names differ between companies and tools, but the flow is the same.

## 2. Severity vs priority

![Severity vs priority quadrant](../images/d04-severity-priority.svg)

> 💡 **In plain words:** **severity** is how badly it hurts; **priority** is how soon we must fix it. A typo in the company name on the home page is low severity but high priority. A crash in a screen used once a year may be high severity but lower priority.

- **Severity:** how badly the bug affects the system (technical impact). Set by the tester.
- **Priority:** how soon it must be fixed (business urgency). Set by the product owner or lead.

| Combination | Example |
| --- | --- |
| High severity, high priority | Checkout crashes for every user |
| High severity, low priority | The app crashes when a user enters 500 items in the cart (almost no one does this) |
| Low severity, high priority | The company logo is misspelled on the home page |
| Low severity, low priority | A tooltip on an old admin screen has a typo |

Common scales: severity = Critical, Major, Minor, Trivial; priority = P1 (fix now) to P4 (fix when possible).

## 3. Writing a good bug report

A good bug report lets a developer reproduce the bug in under 5 minutes without asking you anything.

| Field | Good example |
| --- | --- |
| Title | Cart badge shows 0 after adding an item when logged in as problem_user |
| Environment | Chrome 131, Windows 11, test environment, build 2.4.1 |
| Preconditions | Logged in as problem_user |
| Steps | 1. Open inventory page. 2. Click "Add to cart" on Sauce Labs Backpack. 3. Look at the cart badge. |
| Expected result | Badge shows 1 |
| Actual result | Badge shows nothing; the button does not change to "Remove" |
| Severity / Priority | Major / P2 |
| Attachments | Screenshot, screen recording, console log |
| Reproducibility | 5 out of 5 attempts |

Rules:

- One bug per report.
- Title format: **what** is wrong **where**, **under what condition**.
- Write facts, not blame or opinions.
- Search for duplicates before logging.

## 4. Agile and Scrum for testers

> 💡 **In plain words:** Scrum is like planning a series of two-week road trips instead of one year-long journey: at each stop (the end of a sprint) you show what you built, get feedback and adjust the route.

**Agile** is a way of working in short cycles with frequent feedback. **Scrum** is the most common Agile framework.

### Scrum roles

- **Product owner:** owns the product backlog and decides priorities.
- **Scrum master:** runs the process and removes blockers.
- **Developers:** everyone who builds the product, including testers.

### Scrum events

![Scrum sprint cycle](../images/d04-scrum-sprint.svg)

| Event | When | Tester's role |
| --- | --- | --- |
| Sprint (1 to 4 weeks) | Continuous | Test stories as they are built, not at the end |
| Sprint planning | Sprint start | Estimate testing effort, ask about acceptance criteria |
| Daily stand-up (15 min) | Every day | What I tested, what I will test, what blocks me |
| Backlog refinement | During sprint | Find gaps in upcoming stories early |
| Sprint review | Sprint end | Help demo the working features |
| Retrospective | Sprint end | Suggest quality improvements |

### Artifacts

- **Product backlog:** all the work the product needs.
- **Sprint backlog:** the work chosen for this sprint.
- **Increment:** the working product at the end of the sprint.
- **Definition of done:** the checklist for "finished", for example "code reviewed, tests written and passing, no open major bugs".

## 5. User stories and acceptance criteria

> 💡 **In plain words:** a user story is a customer's wish written on a sticky note: "As a shopper, I want to save my cart, so that I can buy later." **Acceptance criteria** are the conditions under which the customer says "yes, that's what I wanted".

A **user story** describes a need from the user's view:

> As a **returning customer**, I want to **save my address**, so that **checkout is faster next time**.

**Acceptance criteria** are the testable conditions for the story to be done. The Given-When-Then (Gherkin) format makes them easy to turn into tests:

```
Scenario: Saved address is pre-filled
  Given I am logged in and I saved an address on my last order
  When I go to checkout
  Then the address form is pre-filled with my saved address

Scenario: Customer can edit a saved address
  Given my saved address is pre-filled
  When I change the postal code and place the order
  Then the order uses the new postal code
  And the saved address is updated
```

Good stories follow **INVEST**: Independent, Negotiable, Valuable, Estimable, Small, Testable.

Later in the course these Given-When-Then scenarios become automated tests: [Module 2](../Industry-Skills-Modules/Module-2-BDD-with-pytest-bdd-and-Gherkin.md) connects each line to Playwright code with pytest-bdd.

## 6. Hands-on lab: raise 5 bugs in Jira (90 min)

### Step 1: Set up Jira (15 min)

Create a free Jira Scrum project called "Sauce Demo QA". Check the issue type "Bug" exists. Add fields if missing: Environment, Severity.

### Step 2: Find bugs (35 min)

Log in to https://www.saucedemo.com as `problem_user` and `performance_glitch_user`. Look for: wrong images, broken sorting, buttons that do not work, fields that do not accept input, slow pages, wrong cart counts.

### Step 3: Write 5 bug reports (30 min)

Use the template in section 3. Attach a screenshot to each. Set severity and priority and write one line explaining why.

### Step 4: Peer review (10 min)

Swap with a partner. Can they reproduce each bug from your report alone? Improve anything they had to ask about.

## 7. Assignment (due before Day 5)

1. Write 3 user stories for Sauce Demo's checkout with at least 3 Given-When-Then acceptance criteria each.
2. Move one of your bugs through the full life cycle in Jira (New to Closed) and screenshot the history.
3. Give one real-world example (not from these notes) of each severity and priority combination.

## 8. Quiz

<details><summary>1. Who sets severity, and who sets priority?</summary>

The tester usually sets severity (technical impact). The product owner or lead sets priority (business urgency).

</details>

<details><summary>2. Give an example of low severity, high priority.</summary>

A spelling mistake in the company name on the home page, or a wrong price shown on a launch-day banner.

</details>

<details><summary>3. A developer says your bug "works on my machine". What do you do?</summary>

Add exact environment details, test data and a screen recording, check whether it depends on browser, data or user, and reproduce it together if needed.

</details>

<details><summary>4. What is the difference between Reopened and a new bug?</summary>

Reopened means the same bug was not actually fixed. If the fix works but causes a different problem, that is a new bug, usually linked to the original.

</details>

<details><summary>5. What is the definition of done?</summary>

The team's shared checklist of what must be true before a story counts as complete, for example code reviewed, tests passing, acceptance criteria met and documentation updated.

</details>

<details><summary>6. What does the T in INVEST stand for, and why does it matter to testers?</summary>

Testable. If a story has no clear acceptance criteria, it cannot be verified and should go back to refinement.

</details>

<details><summary>7. What are the three Scrum roles?</summary>

Product owner, scrum master, developers (the team, including testers).

</details>

<details><summary>8. What makes a good bug title?</summary>

It says what is wrong, where, and under what condition, in one line, so someone can understand the bug without opening it.

</details>

## 9. Interview questions with model answers

<details><summary>1. Explain the bug life cycle.</summary>

New, assigned, open, fixed, ready for retest, retest, then verified and closed if the fix works, or reopened if not. Side exits: rejected, duplicate, deferred, not a bug. Statuses vary by company, but the flow is the same.

</details>

<details><summary>2. Explain severity and priority with examples of each combination.</summary>

Severity is impact, priority is urgency. High/high: payment fails for everyone. High/low: crash in a rarely used admin report. Low/high: wrong logo on the home page. Low/low: typo in a help page.

</details>

<details><summary>3. What is your role as a tester in a Scrum team?</summary>

Join refinement to clarify acceptance criteria early, estimate testing in planning, test stories as soon as they are ready during the sprint, automate regression tests, report status in stand-up, and help define and enforce the definition of done.

</details>

<details><summary>4. What do you do if a developer rejects your bug?</summary>

Recheck the requirement and the steps. If I am still sure, discuss it with the developer using the requirement and evidence. If we disagree, ask the product owner to decide. Never argue personally; focus on the user impact.

</details>

<details><summary>5. What happens if a bug is found at the end of the sprint?</summary>

Assess severity and priority with the product owner. A critical bug blocks the story from being done. A minor one can be logged and planned into the next sprint, if the product owner agrees.

</details>

## 10. Recap

1. Bugs move from New to Closed, with exits for rejected, duplicate and deferred.
2. Severity is technical impact; priority is business urgency; they can differ.
3. A good bug report can be reproduced by a developer without asking you anything.
4. In Scrum, testers test during the sprint, not after it.
5. Acceptance criteria in Given-When-Then form are tests waiting to be written.
