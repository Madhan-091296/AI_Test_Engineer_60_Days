# 08 · AI usage log and review checklist (Day 14)

Example log for the demo. Replace the numbers with your own when you build your pack.

| Deliverable | Prompt | Generated | Kept | Edited | Deleted | Added by me | Time with AI | Time without (estimate) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Requirement questions | P1 | 14 | 7 | 2 | 5 | 1 | 15 min | 40 min |
| Scenarios | P2 | 34 | 21 | 2 | 11 | 6 | 20 min | 60 min |
| Test cases | P3 | 25 | 11 | 3 | 11 | 6 | 35 min | 120 min |
| Test data | P4 | 20 | 15 | 3 | 2 | 2 | 10 min | 30 min |
| Exploratory ideas | P5 | 20 | 8 | 0 | 12 | 3 | 5 min | 15 min |
| Bug reports | P6 | 3 | 0 | 3 | 0 | 0 | 15 min | 30 min |
| Test plan | P8 | 1 | 0 | 1 | 0 | 0 | 15 min | 45 min |

**What the log shows:** the biggest saving is in scenarios and test cases; the most deletions are out-of-scope and invented items. Bug reports always need editing, because AI cannot see the app.

## Review checklist (completed for this pack)

- [x] Every test case traces to a scenario and acceptance criterion
- [x] No invented rules, messages or payment steps remain
- [x] Boundary and negative cases exist for every input field
- [x] Expected results are specific and observable
- [x] Test cases are atomic and independent
- [x] Test data has one invalid field per invalid row
- [x] No real personal data anywhere
- [x] Bug reports reproduce from the report alone
- [x] Plan has measurable entry and exit criteria
- [x] Summary numbers add up

## AI features in tools (Day 14 demo talking points)

Show, if licences allow: Jira's AI summary of a long bug thread, and test case generation in TestRail, Zephyr or Xray from a Jira story. Compare their output with prompt P3 on the same story, using the checklist above.
