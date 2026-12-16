# Phase 1 Test (Days 1 to 7)

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations · used on [Day 7](Day-07-Responsible-AI-Use-in-QA.md)

**Part A: 30 questions, 45 minutes, 1 mark each.** Write your answers first, then open the answer key. Pass mark: 21 of 30.

## Part A: Questions

**Testing basics (Days 1 and 2)**

1. A developer types `<` instead of `<=`; a customer aged exactly 60 is refused a senior discount. Name the error, the defect and the failure.
2. Which testing principle says that running the same tests again and again stops finding new bugs?
3. Name the six STLC phases in order.
4. Give one entry criterion and one exit criterion for test execution.
5. Verification or validation: a tester reviews the requirement document against the business process.
6. Which test level is done by business users to confirm the system meets their needs?
7. A new build arrives. You check that login, search, cart and checkout open without crashing. Which type of testing is this?
8. Bug #512 is fixed. You run its original steps again. Retesting or regression?
9. Is "the product page loads in under 2 seconds for 1,000 users" functional or non-functional?
10. What shape should a healthy automated test suite have, and why?

**Test design (Day 3)**

11. A field accepts 1 to 50. List the 3-value boundary values.
12. A password must be 8 to 20 characters. List the equivalence partitions for its length.
13. How many rules does a full decision table with 3 yes/no conditions have?
14. Which technique fits "an order can be Placed, Shipped, Delivered or Cancelled"?
15. Give two inputs you would try from error guessing on a name field.
16. What is an invalid transition? Give an example for an order.

**Bugs and Agile (Day 4)**

17. Who usually sets severity, and who sets priority?
18. Give an example of low severity and high priority.
19. A fixed bug fails again on retest. Which status does it get?
20. What are the three Scrum roles?
21. What is the definition of done?
22. Write one Given-When-Then acceptance criterion for "customer can apply a discount code".

**AI basics and prompting (Days 5 and 6)**

23. In one sentence, how does an LLM produce text?
24. What is the context window?
25. Why can the same prompt give different answers on two runs?
26. What is a hallucination? Give a testing example.
27. What do the letters RCTFC stand for?
28. Which single constraint most reduces invented business rules in AI output?

**Responsible AI (Day 7)**

29. You need AI help with a production log that contains customer phone numbers. What do you do?
30. What is prompt injection?

<details><summary>Answer key (open after you finish)</summary>

1. Error: the developer typing `<` instead of `<=`. Defect: the wrong comparison in the code. Failure: the 60-year-old customer is refused the discount.
2. The pesticide paradox.
3. Requirement analysis, test planning, test case design, test environment setup, test execution, test closure.
4. Entry: the build is deployed to the test environment and smoke tests pass. Exit: all planned tests run and no critical or high bugs are open. (Other sensible answers are fine.)
5. Verification (checking a work product against its specification, without running software).
6. User acceptance testing (UAT).
7. Smoke testing.
8. Retesting. Regression would be re-running other tests to check the fix broke nothing else.
9. Non-functional (performance/load).
10. A pyramid: many fast unit tests, fewer integration tests, few slow UI end-to-end tests, for fast and reliable feedback.
11. 0, 1, 2, 49, 50, 51.
12. Shorter than 8 (invalid), 8 to 20 (valid), longer than 20 (invalid); also empty (invalid).
13. 2 × 2 × 2 = 8.
14. State transition testing.
15. Any two of: empty, spaces only, very long text, an apostrophe (O'Brien), accented or non-Latin letters, emoji, numbers, HTML such as `<b>`.
16. An event that must not be allowed in the current state, for example shipping an order that was cancelled.
17. Severity: usually the tester. Priority: the product owner or lead.
18. The company name misspelled on the home page; a wrong price on a launch-day banner.
19. Reopened.
20. Product owner, scrum master, developers (including testers).
21. The team's shared checklist of what must be true before a story counts as complete (code reviewed, tests passing, acceptance criteria met, and so on).
22. For example: "Given my cart total is Rs 1,000, When I apply the code SAVE10, Then the total becomes Rs 900." Any concrete, testable Given-When-Then is fine.
23. It repeatedly predicts the most likely next token from the text so far.
24. The maximum amount of text (in tokens) the model can consider at once: prompt, conversation, documents and its answer.
25. The model samples among several likely next tokens; temperature controls how varied the choices are.
26. A confident answer that is false or invented, for example AI-written test code calling a method that does not exist, or a test case for a rule the requirement never mentions.
27. Role, Context, Task, Format, Constraints.
28. "Use only the rules given; list unclear points as questions instead of assuming."
29. Do not paste it as it is. Mask or remove the personal data (or describe the log's structure), and use only a company-approved tool.
30. Text inside data (a document, web page or user input) that tricks an AI into following it as an instruction instead of treating it as data.

</details>

## Part B: Practical (45 minutes)

The "Refer a friend" task is in [Day 7, section 6](Day-07-Responsible-AI-Use-in-QA.md). Do it before opening the model answer.

<details><summary>Model answer (outline)</summary>

**EP and BVA**

| Field | Valid partitions | Invalid partitions | Boundary values |
| --- | --- | --- | --- |
| Friend's name (2 to 40 characters) | 2 to 40 characters | empty; 1 character; 41+ characters | 1, 2, 40, 41 (3-value: 1, 2, 3, 39, 40, 41) |
| Friend's email | a well-formed address | missing @, missing domain, spaces, empty | (formats, not lengths; add a very long address as error guessing) |
| Friend's mobile (10 digits, starts with 6 to 9) | 10 digits starting 6, 7, 8 or 9 | starts with 0 to 5; 9 or 11 digits; letters; empty | 9, 10 and 11 digits; first digit 5 and 6, 9 |
| Referrals this month (max 5) | 0 to 4 already made (the new one is allowed) | 5 already made (the 6th is refused) | 4th, 5th and 6th referral in a month |

**Decision table for the credit rule** (credit of Rs 100 is given only when all conditions hold):

| Condition / Action | R1 | R2 | R3 | R4 |
| --- | --- | --- | --- | --- |
| Friend is not an existing customer | Y | Y | N | Y |
| Within 5 referrals this month | Y | Y | Y | N |
| Friend placed their first order | Y | N | - | - |
| **Rs 100 credit** | Y | N (not yet) | N (refused at referral) | N (refused at referral) |

Questions the table raises for the product owner: is the month a calendar month or the last 30 days? What happens if the friend's first order is cancelled or returned: is the credit taken back?

**Prompt review:** a good answer lists what the AI invented (for example a referral code field, an email confirmation step, a credit expiry) and deletes it, and adds what it missed (the 6th referral, a mobile starting with 5, cancelled first orders).

**Bug report:** one bug per report, with a title saying what, where and when, exact steps, expected and actual results, environment, severity and priority with a reason.

</details>
