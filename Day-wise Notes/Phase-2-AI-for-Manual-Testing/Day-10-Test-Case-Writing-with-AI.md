# Day 10: Test Case Writing with AI

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you turn scenarios into detailed test cases that any tester can run, and you use AI to write them in a format ready for Excel or a test management tool. You will produce 30 test cases for a payment module, then write the ShopEasy checkout test cases that you automate on Day 25.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Anatomy of a good test case, writing rules, AI generation to CSV, review checklist |
| Hands-on lab | 90 min | 30 test cases for a payment module in Excel |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Write test cases with all standard fields.
2. Apply the rules that make test cases clear, atomic and reusable.
3. Generate test cases with AI as CSV and open them in Excel.
4. Review AI test cases with a checklist and fix common problems.
5. Link test cases to requirements for traceability.

**Before you start.** Days 3 and 9 done; Excel or Google Sheets.

## At work: where today's skill is used

> 🏢 **At work.** Your team is going on holiday and a new contractor will run your regression suite next week. If your test cases say "check payment works", the contractor cannot tell pass from fail. If they say exactly what to enter and what must appear, anyone can run them, and they can later be automated. Today you write that kind of test case.

## 1. Anatomy of a test case

![Test case anatomy](../images/d10-test-case-anatomy.svg)

> 💡 **In plain words:** a test case is a recipe card: a name, ingredients (**test data** and **preconditions**), numbered steps, and a photo of the finished dish (**expected result**) to compare against.

| Field | Purpose | Example |
| --- | --- | --- |
| Test case ID | Unique reference | TC-PAY-007 |
| Requirement ID | Traceability | REQ-PAY-03 |
| Title | What is tested, in one line | Card payment fails with an expired card |
| Preconditions | State needed before step 1 | User logged in, cart total Rs 1,200 |
| Test data | Exact values | Card 4111 1111 1111 1111, expiry 01/24, CVV 123 |
| Steps | Numbered actions | 1. Go to payment 2. Select Card 3. Enter data 4. Click Pay |
| Expected result | What must happen, observable | Error "Your card has expired" shown; no order created; no amount charged |
| Priority | Run order | High |
| Type | Positive, negative, boundary... | Negative |
| Actual result, status | Filled during execution | Pass / Fail / Blocked |

## 2. Rules for good test cases

> 💡 **In plain words:** write each case so that a stranger could run it tomorrow and reach the same verdict as you, without asking you a single question.

1. **Atomic:** one test case checks one thing. "Login and change password" is two test cases.
2. **Specific expected result:** "Error message shown" is weak; "Error 'Your card has expired' shown below the card field" is strong.
3. **Exact test data:** not "enter an invalid card" but the actual number.
4. **Independent:** each test sets up its own preconditions and does not depend on another test running first.
5. **Simple language, active voice:** "Click Pay", not "The Pay button should be clicked".
6. **Check side effects:** after a failed payment, no order is created and no money is taken.
7. **Reusable:** avoid hard-coding things that change daily (dates: write "today + 1 day").

## 3. Generating test cases with AI as CSV

CSV (comma-separated values) opens directly in Excel and imports into TestRail, Zephyr and Xray.

```
ROLE: You are a senior QA engineer writing test cases for a payments team.

CONTEXT: Requirements between <req> tags.
<req>
REQ-PAY-01: Payment methods: Card, UPI, Net banking.
REQ-PAY-02: Card number 16 digits, expiry MM/YY not in the past, CVV 3 digits.
REQ-PAY-03: Expired card shows "Your card has expired".
REQ-PAY-04: UPI ID format name@bank; the payment request expires after 5 minutes.
REQ-PAY-05: Order is created only after payment succeeds.
REQ-PAY-06: On failure, the user can retry up to 3 times; then the order is cancelled.
REQ-PAY-07: Amounts are in rupees with 2 decimal places; minimum Rs 1.
</req>

TASK: Write 30 test cases covering every requirement with positive, negative and boundary cases.

FORMAT: Output ONLY CSV, no explanation, with this header:
TC_ID,Req_ID,Title,Preconditions,Test_Data,Steps,Expected_Result,Priority,Type
Put each field in double quotes. Number steps inside the Steps field like "1. ... 2. ...".

CONSTRAINTS: Use only the rules above; do not invent error messages except REQ-PAY-03's.
Where the expected message is unknown, write "Error message shown (text to confirm)".
Use test card numbers only, never real-looking personal data.
```

Then:

1. Copy the CSV output into a text file and save it as `payment_tests.csv`.
2. Open it in Excel (or File > Import in Google Sheets).
3. If everything lands in one column, use Data > Text to Columns with comma as the delimiter.

## 4. Review checklist for AI test cases

| Check | Common AI problem |
| --- | --- |
| Every requirement has tests | Some requirements (often timeouts, retries) are skipped |
| Boundaries covered | 15 and 17 digit card numbers missing; Rs 0.99 and Rs 1.00 missing |
| Expected results specific | "Payment should fail" with no message or side effect |
| No invented messages or rules | Made-up error texts, made-up limits |
| Atomic | Several checks bundled in one case |
| Test data valid | Card numbers that do not match the rule they test |
| No duplicates | Same case with different wording |
| Side effects checked | Missing "no order created, no charge" |

Keep a small log: generated 30, kept 18, edited 9, deleted 3, added 6 of my own. This is a good number to report to a manager.

## 5. Hands-on lab: 30 test cases for a payment module (90 min)

### Step 1: Generate (15 min)

Run the prompt in section 3. Save and open the CSV in Excel.

### Step 2: Review (35 min)

Add three columns to the sheet: `Review` (Keep / Edit / Delete), `Reason`, `Reviewer notes`. Apply the checklist to every row.

### Step 3: Fill the gaps (25 min)

Using Day 3 techniques, add the cases AI missed. At minimum check:

- Card: 15, 16 and 17 digits; expiry this month, last month; CVV 2, 3 and 4 digits.
- Amount: Rs 0.99, Rs 1.00, Rs 1.01.
- Retries: 2nd, 3rd and 4th failure.
- UPI: request at 4 minutes 59 seconds and 5 minutes 01 seconds.

### Step 4: Traceability (15 min)

Build a pivot or simple table: requirement ID → number of test cases. Every requirement must have at least 2.

## 6. Assignment (due before Day 11)

1. Finish the payment sheet: at least 30 reviewed test cases with full traceability.
2. Write 15 test cases for **ShopEasy's checkout**, the course's practice shop, from its [requirements](../../Real-Time-Project/docs/requirements.md) (REQ-CHK-01 to REQ-CHK-03 and REQ-CART), using AI plus review. Include at least: a complete UPI order, a mobile number starting with 5, a PIN code starting with 0, a missing state, a card failing the Luhn check, cash on delivery at Rs 5,000 or more, express delivery adding Rs 149, and the cart being empty after the order. You install ShopEasy on Day 18 and automate these cases on Day 25, so make the steps and expected results exact.
3. Report your keep/edit/delete/add numbers for both.

## 7. Quiz

<details><summary>1. What does "atomic" mean for a test case?</summary>

It tests one thing only, so a failure points to exactly one problem.

</details>

<details><summary>2. Improve this expected result: "Error should come".</summary>

"The error 'Your card has expired' is shown below the expiry field; no order is created; the user stays on the payment page."

</details>

<details><summary>3. Why ask AI for CSV output?</summary>

CSV opens in Excel and imports into test management tools without retyping.

</details>

<details><summary>4. Why should test cases be independent?</summary>

So they can run in any order or alone, and one failure does not cause others to fail or block.

</details>

<details><summary>5. What side effects would you check after a failed payment?</summary>

No order created, no money charged, cart still contains the items, retry count updated, and an appropriate message shown.

</details>

<details><summary>6. What is traceability?</summary>

The link between requirements and test cases (and defects), showing every requirement is covered.

</details>

## 8. Interview questions with model answers

<details><summary>1. What fields does a test case have?</summary>

ID, requirement ID, title, preconditions, test data, steps, expected result, priority, type, and during execution: actual result and status. Optional: module, author, automation status.

</details>

<details><summary>2. How do you write test cases for a payment gateway?</summary>

Cover each method (card, UPI, net banking) with positive, negative and boundary data; failures, timeouts and retries; double-click and refresh during payment; side effects such as no duplicate charges or orders; amount precision; and security such as masked card data and HTTPS. Use the gateway's sandbox test cards.

</details>

<details><summary>3. How much time does AI save you in test case writing, and how do you keep quality?</summary>

Typically it drafts in minutes what took hours, but I review every case with a checklist: coverage, boundaries, specific expected results, no invented rules, atomic, no duplicates. I track keep, edit and delete rates to show the real saving.

</details>

## 9. Recap

1. A good test case is atomic, specific, independent and has exact data.
2. Expected results must be observable, including side effects.
3. Ask AI for CSV, then review it in Excel with a checklist.
4. Fill AI's gaps using boundary values and state transitions.
5. Traceability proves every requirement is covered.
