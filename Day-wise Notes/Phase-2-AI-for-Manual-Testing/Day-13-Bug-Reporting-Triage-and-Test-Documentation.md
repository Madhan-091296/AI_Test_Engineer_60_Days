# Day 13: Bug Reporting, Triage and Test Documentation with AI

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Two kinds of documents carry a tester's work to the rest of the team: **bug reports** (what is broken) and **test documentation** (what we tested and whether we can release). Today you use AI to draft both faster (turning rough notes into bug reports, suggesting severity, spotting duplicates, summarising logs, drafting test plans and summary reports) and you learn to review the drafts critically, because AI fills gaps with confident filler.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Part A: bug reports, severity, duplicates, logs, triage. Part B: strategy vs plan, test plan sections, RTM, metrics, summary report, release notes, AI drafting |
| Hands-on lab | 105 min | Improve poor bug reports, summarise a stack trace, generate and review a test plan, build an RTM and summary |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Turn rough notes into a complete bug report with AI, with gaps marked instead of guessed.
2. Use AI to suggest severity against your team's definitions, find possible duplicates and summarise logs safely.
3. Take part in a bug triage meeting.
4. Tell a test strategy from a test plan, and fill in the sections of a test plan.
5. Build a requirements traceability matrix and a test summary report with the right metrics.
6. Review AI-drafted documents for generic filler and invented facts.

**Before you start.** Days 4, 9 and 10 done; your Jira project from Day 4.

## At work: where today's skill is used

> 🏢 **At work.** It's release day. The release manager asks three questions: what did we test, what is still broken, and is it safe to go? You answer with a test summary report, a list of open bugs ranked by risk, and a traceability matrix showing every requirement was tested. Good documentation is what lets a whole company decide in ten minutes.

## Part A: Bug reports and triage

## 1. From rough notes to a bug report

![Notes to bug report](../images/d13-notes-to-report.svg)

Testers often write quick notes while testing: *"prob user - cart badge wrong after add, backpack, chrome, sometimes?"*. AI can turn these into a full report.

```
ROLE: You are a QA engineer writing bug reports for developers.

TASK: Turn my rough notes into a bug report with these fields:
Title (what, where, condition; max 15 words), Environment, Preconditions,
Steps to reproduce (numbered), Expected result, Actual result,
Reproducibility, Suggested severity with one-line reason, Attachments needed.

CONSTRAINTS: Use ONLY facts in my notes. Where a field is missing,
write "[TO FILL: ...]" saying what information is needed. Do not guess versions or data.

NOTES:
"""
problem_user on saucedemo, chrome latest windows. added backpack, badge didn't change,
button still says add to cart. tried 3 times same. bike light works fine.
"""
```

The `[TO FILL]` instruction is the key: it stops AI inventing details and shows you what to collect.

## 2. Severity and priority suggestions

Ask AI to suggest severity, but make it give reasons, and remember that **priority is a business decision**.

```
Suggest severity (Critical / Major / Minor / Trivial) for this bug, using these definitions:
Critical: blocks a core flow for all users, data loss, security breach, no workaround.
Major: core flow broken for some users, or a workaround exists.
Minor: non-core function wrong, easy workaround.
Trivial: cosmetic, no functional impact.
Explain in 2 lines which definition fits and why. Bug: <paste>
```

Giving the definitions makes the suggestion consistent with your team's scale, not the AI's guess.

## 3. Finding duplicates

Before logging, search your tracker. AI helps compare a new bug with a list of open ones:

```
Here is a new bug and a list of 15 open bugs (ID and title only).
List any open bugs that might be the same issue or the same root cause,
with a confidence (high/medium/low) and one-line reason. If none, say "No likely duplicates."
New bug: ...
Open bugs: ...
```

Many tools now have this built in (Jira's similar-issues feature, for example). Either way, a human makes the final call: same symptom does not always mean same cause.

## 4. Summarising logs and stack traces

Logs are long; AI is good at finding the important line.

```
This is a browser console log and server error from a failed checkout.
1. Identify the first error and the most likely root cause.
2. Quote the exact lines that support this.
3. Suggest what a developer should check first.
Do not speculate beyond the log.
<log>
...
</log>
```

**Before pasting logs:** remove tokens, cookies, emails, names, IP addresses and anything confidential (Day 7). Logs are one of the most common ways secrets leak.

## 5. Bug triage

> 💡 **In plain words:** triage comes from hospitals: in a busy emergency room, staff quickly decide who is treated first. Bug triage does the same for a list of bugs: fix now, fix later, or won't fix.

**Triage** is a regular meeting (often daily or twice a week) where the team reviews new bugs.

| Who | Role |
| --- | --- |
| QA lead or tester | Presents each bug, confirms reproducibility |
| Product owner | Sets priority, decides fix now or defer |
| Developer lead | Estimates effort, assigns developers |

For each bug they decide: valid or not; duplicate or not; severity and priority; assignee; target release. Testers make triage fast by writing clear titles and complete reports.

## Part B: Test documentation

## 6. Test strategy vs test plan

![Test documents](../images/d14-test-documents.svg)

> 💡 **In plain words:** the **strategy** is the company's general travel policy ("we fly economy, we always buy insurance"); the **plan** is the itinerary for one specific trip (dates, people, bookings).

| | Test strategy | Test plan |
| --- | --- | --- |
| Level | Organisation or product | One project or release |
| Changes | Rarely | Every release |
| Content | General approach, levels, tools, environments, automation policy | Scope, schedule, resources, risks, criteria for this release |
| Owner | QA manager | QA lead |

In Agile teams, the plan is often a short page per release or epic, not a 40-page document.

## 7. Test plan sections

| Section | What to write |
| --- | --- |
| Introduction and objectives | What release, what goal |
| Scope: in and out | Features to test; features explicitly not tested and why |
| Approach | Test levels and types, manual vs automated, techniques |
| Environments | URLs, devices, browsers, test data |
| Entry and exit criteria | When to start; when testing is done |
| Suspension and resumption criteria | When to pause testing (for example, smoke fails) |
| Deliverables | Test cases, bug reports, summary report |
| Schedule | Milestones and dates |
| Roles and responsibilities | Who does what |
| Risks and mitigations | What could go wrong and the backup plan |
| Tools | Jira, TestRail, Playwright with Pytest, Postman, etc. |
| Approvals | Who signs off |

## 8. Requirements traceability matrix (RTM)

> 💡 **In plain words:** an RTM is a checklist that links each promise (requirement) to its proof (test cases and results), so nothing promised to the customer is left untested.

The RTM links each requirement to its test cases, results and defects.

| Req ID | Requirement | Test cases | Status | Defects |
| --- | --- | --- | --- | --- |
| REQ-PAY-02 | Card validation | TC-PAY-004 to 011 | 7 pass, 1 fail | BUG-112 |
| REQ-PAY-05 | Order only after payment | TC-PAY-020, 021 | 2 pass | - |
| REQ-PAY-06 | Retry 3 times | - | Not covered | - |

It answers: is every requirement tested? Which requirements are at risk? (Here REQ-PAY-06 has no tests: a gap.)

## 9. Test summary report and metrics

The test summary (or closure) report tells stakeholders whether the release is ready.

| Section | Example |
| --- | --- |
| Scope tested | Checkout, payments, order history |
| Execution summary | 240 planned, 236 executed, 221 passed, 12 failed, 3 blocked |
| Defects | 34 found: 1 critical (fixed), 6 major (5 fixed, 1 deferred), 27 minor |
| Open risks | BUG-208 (deferred): refund email delayed |
| Not tested | Net banking for 2 banks (sandbox down) |
| Recommendation | Go, with one known issue documented |

Useful metrics:

- **Pass rate** = passed / executed × 100.
- **Execution progress** = executed / planned × 100.
- **Defect density** = defects / size (per module or per story).
- **Defect leakage** = bugs found in production / total bugs × 100 (lower is better).
- **Defect removal efficiency (DRE)** = bugs found before release / total bugs × 100.
- **Requirement coverage** = requirements with tests / total requirements × 100.

## 10. Release notes

Short, user-facing (or internal) notes: new features, fixed bugs, known issues. Testers often draft the known-issues section.

## 11. Using AI for test documentation

AI drafts these documents well because they have a standard structure. The risks:

- **Generic filler:** "Testing will be thorough and comprehensive." Delete it.
- **Invented facts:** dates, team names, environments, tools you do not use.
- **Wrong scope:** features that are not in this release.

Prompt pattern:

```
ROLE: You are a QA lead writing a test plan for one release.
CONTEXT: <release details: features, team size, dates, tools, environments, known risks>
TASK: Write a test plan with these sections: <the sections from section 7>.
CONSTRAINTS: Use only the facts I gave. Where a fact is missing, write [TBD: what is needed].
Keep it under 2 pages. No generic statements that would fit any project.
```

## 12. Hands-on lab (105 min)

### Part A: Improve poor bug reports (30 min)

Rewrite each using AI with the prompt in section 1, then fill the `[TO FILL]` gaps by reproducing on Sauce Demo where possible.

1. "Login not working."
2. "Sorting is broken on problem user."
3. "Checkout page error when I click continue, please fix ASAP!!!"
4. "Images wrong."
5. "Site slow."

For each, record: what AI added, what it asked for, what you had to find yourself.

### Part B: Log summary (15 min)

Use this sample stack trace (or a masked one from your own work):

```
Traceback (most recent call last):
  File "app/checkout.py", line 88, in place_order
    total = calculate_total(cart.items, user.discount)
  File "app/pricing.py", line 41, in calculate_total
    return subtotal - (subtotal * discount.percent / 100)
AttributeError: 'NoneType' object has no attribute 'percent'
```

Ask AI for the root cause. Expected: `user.discount` is `None` for users with no discount, and `calculate_total` does not handle that. Write the bug report a tester would raise from this.

### Part C: Generate and review a test plan (45 min)

> Release 3.2 of the Sauce Demo store, 2 weeks of testing. Features: new "Save for later" in the cart; sort by rating; checkout now requires a phone number. Team: 2 testers, 1 automation engineer. Tools: Jira, TestRail, Playwright with Pytest. Environments: QA and staging. Browsers: Chrome, Firefox, Safari (latest). Risk: the payment sandbox is unstable.

1. Generate the plan with the prompt in section 11.
2. Review it line by line:

Go through the plan line by line and mark each problem:

| Line or section | Problem type (generic / invented / wrong scope / missing) | Fix |
| --- | --- | --- |

Check especially: are entry and exit criteria measurable? Are out-of-scope items listed? Is the payment risk handled with a real mitigation?

3. Rewrite it to one and a half pages, every sentence specific to this release.

### Part D: RTM and summary report (15 min)

Create an RTM for the 3 features with fictional results, and ask AI to draft a test summary report from these numbers: 120 planned, 115 executed, 104 passed, 8 failed, 3 blocked; 21 bugs (0 critical, 4 major, 17 minor), 1 major open. Check the AI's arithmetic.

## 13. Assignment (due before Day 14)

1. Log your improved bug reports in Jira with screenshots, and run a mock triage of them with two classmates (tester, product owner, developer lead).
2. Add a "notes to bug report" template to your prompt library, tuned with your team's severity definitions.
3. Submit the improved test plan with your review table.
4. Calculate pass rate, execution progress, DRE and defect leakage for: 250 planned, 240 executed, 228 passed; 57 bugs found before release, 3 found in production. (Answers: 95%, 96%, 95%, 5%.)

## 14. Quiz

<details><summary>1. Why tell the AI to write "[TO FILL]" for missing information?</summary>

So it does not invent details like versions or steps, and shows you exactly what you still need to collect.

</details>

<details><summary>2. Who decides priority in triage?</summary>

The product owner (business urgency), with input from QA and development.

</details>

<details><summary>3. Why give AI your team's severity definitions?</summary>

So its suggestion follows your team's scale consistently instead of its own idea of severity.

</details>

<details><summary>4. What must you remove from a log before pasting it into AI?</summary>

Tokens, passwords, cookies, personal data such as emails and names, IP addresses and any confidential details.

</details>

<details><summary>5. Two bugs show the same error message. Are they duplicates?</summary>

Not necessarily. They may have different root causes or steps. Check the steps and conditions before marking a duplicate.

</details>

<details><summary>6. Which document changes every release: strategy or plan?</summary>

The test plan. The strategy is longer-lived and organisation-wide.

</details>

<details><summary>7. What does an RTM show?</summary>

The mapping from requirements to test cases, their results and defects, showing coverage gaps.

</details>

<details><summary>8. 190 executed, 171 passed. What is the pass rate?</summary>

171 / 190 × 100 = 90%.

</details>

<details><summary>9. 40 bugs found before release, 4 in production. What is the DRE?</summary>

40 / 44 × 100 ≈ 90.9%.

</details>

<details><summary>10. Why list out-of-scope items in a test plan?</summary>

So everyone knows what is not being tested and accepts that risk, avoiding wrong assumptions later.

</details>

<details><summary>11. Name two common problems in AI-drafted test plans.</summary>

Generic filler, invented facts (dates, tools, teams), and wrong scope.

</details>

## 15. Interview questions with model answers

<details><summary>1. What makes a good bug report?</summary>

A clear title (what, where, condition), environment, preconditions, numbered reproducible steps, expected and actual results, severity, reproducibility rate and evidence such as screenshots and logs. A developer should reproduce it without asking questions.

</details>

<details><summary>2. How do you use AI in defect management?</summary>

To turn notes into structured reports, suggest severity against our definitions, find possible duplicates and summarise logs. I make it mark missing information instead of guessing, mask data before pasting, and verify everything.

</details>

<details><summary>3. What happens in a bug triage meeting?</summary>

New bugs are reviewed: confirmed valid or rejected, checked for duplicates, given severity and priority, assigned to a developer and a target release. QA presents and clarifies the bugs.

</details>

<details><summary>4. What does a test plan contain?</summary>

Objectives, scope in and out, approach, environments, entry and exit criteria, suspension criteria, deliverables, schedule, roles, risks and mitigations, tools and approvals.

</details>

<details><summary>5. Which test metrics do you report?</summary>

Execution progress, pass rate, defects by severity and status, requirement coverage, and after release, defect leakage or DRE. I choose metrics that help a go/no-go decision, not vanity numbers.

</details>

<details><summary>6. How do you decide if a release is ready?</summary>

Against the exit criteria: planned tests executed, pass rate above the agreed level, no open critical or high bugs (or accepted exceptions), all requirements covered, and known risks documented and accepted by the product owner.

</details>

## 16. Recap

1. AI turns rough notes into structured bug reports; make it mark gaps instead of guessing.
2. Give AI your severity definitions; priority stays a business decision; mask logs before pasting.
3. A test strategy is long-term; a test plan is per release, with measurable entry and exit criteria.
4. The RTM proves coverage; summary reports give numbers and a clear go/no-go recommendation.
5. AI drafts documents fast; remove filler and invented facts before anyone reads them.
