# Phase 2 Demo: AI for Manual Testing (Days 8-14)

**Scenario:** release 3.2 of Sauce Demo adds nothing new on the real site, so we test the existing checkout journey as if it were new. In one live session you take a vague requirement through every manual testing activity, using AI at each step and reviewing its output, and end with a complete test pack. The finished pack is in [test-pack/](test-pack/); it is also the model answer for the Day 14 mini project.

## Concept → demo map

| Day | Concept | Demo step | Artifact |
| --- | --- | --- | --- |
| 8 | Requirement analysis with AI, ambiguity patterns, question list | Step 1 | [01-requirement-analysis.md](test-pack/01-requirement-analysis.md) |
| 9 | Scenarios from stories, AI generation, pruning, coverage | Step 2 | [02-scenarios.md](test-pack/02-scenarios.md) |
| 10 | Detailed test cases, CSV/Excel, review checklist, traceability | Step 3 | [03-test-cases.csv](test-pack/03-test-cases.csv) |
| 11 | Test data categories, one invalid field per row, masking | Step 4 | [04-test-data.csv](test-pack/04-test-data.csv) |
| 12 | Charter, time-boxed session, heuristics, AI attack ideas | Step 5 | [05-exploratory-session.md](test-pack/05-exploratory-session.md) |
| 13 | Notes → bug reports with AI, severity suggestions, log summary, triage | Step 6 | [06-bug-reports.md](test-pack/06-bug-reports.md) |
| 13 | Test plan, RTM, metrics, summary report | Step 7 | [07-plan-rtm-summary.md](test-pack/07-plan-rtm-summary.md) |
| 14 | AI tools, AI usage log, review checklist | Step 8 | [08-ai-usage-log.md](test-pack/08-ai-usage-log.md) |

All prompts used are in [prompts.md](prompts.md).

## Live demo steps (about 3 hours, or one step per day)

### Step 1: Requirement analysis (Day 8, 18 min)

1. Show the vague requirement at the top of artifact 01.
2. Students list ambiguities by hand for 5 minutes.
3. Run prompt P1 in an AI tool. Compare: what did AI find that students missed, and vice versa?
4. Show where the AI **invented** a rule (it usually suggests a postal code format). Remove it.
5. Show the final prioritised question list.

### Step 2: Scenarios (Day 9, 18 min)

1. Run prompt P2. Paste the output.
2. Prune it live: mark duplicates, out-of-scope ("payment by card": Sauce Demo has none), invented rules and vague items.
3. Show the coverage matrix: every acceptance criterion has positive and negative scenarios.

### Step 3: Test cases to Excel (Day 10, 28 min)

1. Run prompt P3, which asks for CSV.
2. Save as `test_cases.csv` and open in Excel (Data → Text to Columns if needed).
3. Add `Review`, `Reason` columns and review 10 rows live with the checklist.
4. Execute 5 test cases on the real site and fill `Actual` and `Status`. Show the finished file.

### Step 4: Test data (Day 11, 14 min)

Run prompt P4. Validate a few rows with Excel formulas (`=LEN(D2)`). Show the rule "one invalid field per row" and why.

### Step 5: Exploratory session (Day 12, 28 min)

1. Read the charter. Ask AI for attack ideas (prompt P5).
2. Run a 20-minute time-boxed session live with `problem_user` and `error_user` (use the class as "second pair of eyes").
3. Show the session notes, then the AI-written report from those notes, and check it invented nothing.

### Step 6: Bug reports and triage (Day 13, 23 min)

1. Take 3 rough notes from the session. Run prompt P6 for each; fill the `[TO FILL]` gaps by reproducing.
2. Run prompt P7 on the fictional stack trace in artifact 06; compare its root cause with the real one.
3. Mock triage: instructor as product owner, one student as developer lead.

### Step 7: Plan, RTM, summary (Day 13, 23 min)

Generate the plan with prompt P8, then review it live for generic filler and invented facts. Show the RTM, calculate pass rate and execution progress, and read the go/no-go recommendation.

### Step 8: AI usage log (Day 14, 10 min)

Show the keep/edit/delete numbers for each deliverable. Ask: where did AI save the most time, and where did reviewing cost more than it saved?

## Break it on purpose

- Give AI the requirement **without** the line "do not invent rules" and count how many invented rules appear.
- Ask for test data with two invalid fields in one row; ask students why the test is now useless.

## Student exercises (make it your own)

1. Build the same pack for the product sorting and product detail features.
2. Do it for another demo site (https://automationexercise.com) with at least 30 test cases.
3. Keep your own AI usage log and report your keep/edit/delete rates.
