# Phase 2 Test (Days 8 to 14)

AI Test Engineer Course · Phase 2: AI for Manual Testing · used after [Day 14](Day-14-AI-Tools-for-Manual-Testers.md)

**20 questions, 30 minutes, 1 mark each.** Write your answers first, then open the answer key. Pass mark: 14 of 20. The Day 14 mini project is the practical part of this phase.

## Questions

**Requirements and scenarios (Days 8 and 9)**

1. Rewrite "the search should be fast" as a testable requirement.
2. Name three ambiguity patterns to hunt for in a requirement.
3. Why should a requirement-review prompt tell the AI "do not answer your own questions"?
4. What is the difference between a test scenario and a test case?
5. An AI lists "Verify payment by UPI" for a story that has no payment step. What do you do?
6. What does a coverage matrix show?

**Test cases and data (Days 10 and 11)**

7. What does "atomic" mean for a test case?
8. Improve this expected result: "Error should come."
9. Why ask the AI for CSV output when generating test cases?
10. Why should each invalid row of test data have only one invalid field?
11. Name two masking techniques.
12. An AI-generated row is labelled "valid" and has a 9-digit mobile number (the rule is 10 digits). Which review step catches it?

**Exploratory testing (Day 12)**

13. Complete the charter format: "Explore ... with ... to discover ...". Write one for a cart.
14. What does SFDIPOT stand for?
15. How is exploratory testing different from ad hoc testing?

**Bugs and documents (Day 13)**

16. Why tell the AI to write "[TO FILL]" in a bug report when information is missing?
17. Who decides priority in triage?
18. 300 tests executed, 282 passed. What is the pass rate?
19. 47 bugs found before release, 3 in production. What is the defect removal efficiency (DRE)?
20. Name two common problems in AI-drafted test plans.

<details><summary>Answer key (open after you finish)</summary>

1. For example: "Search results appear within 1 second for 95% of searches on a 4G connection." Any version with a number and conditions is fine.
2. Any three of: vague adjectives, undefined limits, missing error behaviour, missing roles, weasel words ("etc."), unclear pronouns, missing states, time and date gaps, conflicts.
3. If it answers them, it invents business rules that look like facts and can end up in test cases.
4. A scenario is one line saying what to test; a test case gives the preconditions, steps, data and expected result.
5. Remove it as out of scope, or turn it into a question for the product owner.
6. Which scenarios or tests cover which requirements, so uncovered requirements are visible.
7. It checks one thing only, so a failure points to one problem.
8. For example: "The message 'Your card has expired' is shown below the expiry field; no order is created; the user stays on the payment page."
9. CSV opens in Excel and imports into test management tools without retyping.
10. So you know which field caused the rejection and can check its exact error message.
11. Any two of: substitution, shuffling, partial masking, format-preserving masking, nulling out (and consistency across tables).
12. Checking every row against the rules (for example with `=LEN()` in Excel): AI often mislabels rows.
13. For example: "Explore the cart with rapid add and remove actions and two browser tabs to discover problems with item counts and totals."
14. Structure, Function, Data, Interfaces, Platform, Operations, Time.
15. Exploratory testing has a charter, a time box, notes and a debrief; ad hoc testing has no plan or record.
16. So the AI does not invent versions, steps or data, and you can see what you still need to collect.
17. The product owner (business urgency), with input from QA and development.
18. 282 / 300 × 100 = 94%.
19. 47 / (47 + 3) × 100 = 94%.
20. Any two of: generic filler, invented facts (dates, tools, team names), wrong scope.

</details>
