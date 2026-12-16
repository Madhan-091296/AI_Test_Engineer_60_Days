# Prompts used in the Phase 2 demo

## P1 · Requirement review (Day 8)

```
ROLE: You are a senior QA analyst reviewing requirements before development.
CONTEXT: The requirement is between <req> tags, for an online store's checkout.
TASK, in steps:
1. List every explicit business rule, numbered.
2. List assumptions a developer would have to make.
3. List ambiguities and contradictions, quoting the exact words.
4. List missing edge cases and error scenarios.
5. Write clarification questions for the product owner, grouped by topic.
CONSTRAINTS: Do not invent rules. Do not answer your own questions.
<req>
Shoppers can check out their cart. They enter their details and see a summary before confirming.
Tax is added. After confirming, they see a thank-you message. They can cancel at any time.
The checkout should be quick and easy to use.
</req>
```

## P2 · Scenarios (Day 9)

```
ROLE: Senior QA engineer for an e-commerce site.
CONTEXT:
<story>
As a shopper, I want to check out my cart so that I can buy the items.
AC1: Checkout requires first name, last name and postal code.
AC2: The overview shows item total, tax (8%) and total.
AC3: Finish places the order and shows "Thank you for your order!".
AC4: Cancel on the information page returns to the cart; on the overview, to the product list.
AC5: The cart is empty after the order is placed.
</story>
TASK: One-line scenarios starting with "Verify", grouped: Positive, Negative, Boundary/Edge,
Navigation, Non-functional. Add the AC each covers, or "Risk".
CONSTRAINTS: No invented fields, limits or messages. Unclear rules go under "Questions". 25-35 scenarios, no duplicates.
```

## P3 · Test cases as CSV (Day 10)

```
ROLE: Senior QA engineer.
CONTEXT: <same story as P2>. Site: https://www.saucedemo.com, user standard_user / secret_sauce.
Known messages: "Error: First Name is required", "Error: Last Name is required",
"Error: Postal Code is required", "Thank you for your order!".
TASK: Write 25 test cases.
FORMAT: Output ONLY CSV with header:
TC_ID,Req_ID,Title,Preconditions,Test_Data,Steps,Expected_Result,Priority,Type
Quote every field. Number steps inside Steps.
CONSTRAINTS: Use only the rules and messages given. Unknown message → "Error message shown (text to confirm)".
```

## P4 · Test data (Day 11)

```
Generate 20 rows of checkout test data as CSV:
Row_ID,First_Name,Last_Name,Postal_Code,Category,Field_Under_Test,What_It_Tests,Expected
10 valid, 6 invalid (each with exactly ONE invalid field), 4 edge cases.
Rules: all three fields required. Use names from many Indian and world languages,
including long names, names with apostrophes and hyphens. All data fictional.
```

## P5 · Exploratory attack ideas (Day 12)

```
You are an expert exploratory tester. I am testing an e-commerce cart and checkout
(add/remove, cart badge, checkout info form, overview totals, finish, cancel, back button, menu reset).
List 20 test ideas most likely to find bugs, grouped by: data, rapid actions, navigation and state,
multiple tabs, session. One line each on why it might find a bug.
```

## P6 · Notes to bug report (Day 13)

```
Turn my notes into a bug report: Title (what, where, condition; max 15 words), Environment,
Preconditions, Steps, Expected, Actual, Reproducibility, Suggested severity (Critical: core flow
blocked for all, no workaround; Major: core flow broken for some or workaround exists;
Minor: non-core; Trivial: cosmetic) with a one-line reason.
Use ONLY facts in my notes. Write [TO FILL: ...] for missing information.
NOTES: """{{notes}}"""
```

## P7 · Stack trace analysis (Day 13)

```
This is a (masked) error from a failed checkout. Identify the first error and the most likely
root cause, quote the lines that support it, and say what a developer should check first.
Do not speculate beyond the log. <log>{{log}}</log>
```

## P8 · Test plan (Day 13)

```
ROLE: QA lead.
CONTEXT: Release 3.2 of Sauce Demo, checkout journey. 2 testers, 3 days. Tools: Jira, Excel.
Environments: https://www.saucedemo.com, Chrome and Firefox latest, one Android phone.
Known risk: error_user and problem_user builds have known defects.
TASK: One-page test plan: objective, scope in/out, approach, environments, entry/exit criteria,
suspension criteria, deliverables, schedule, risks and mitigations.
CONSTRAINTS: Only these facts; missing facts → [TBD]. No generic statements.
```
