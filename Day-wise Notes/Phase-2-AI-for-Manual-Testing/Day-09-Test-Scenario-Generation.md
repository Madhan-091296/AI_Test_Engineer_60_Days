# Day 9: Test Scenario Generation

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

A test scenario is a one-line answer to "what should we test?". Today you learn to write scenarios from user stories, to generate them with AI, and most importantly to review and prune AI's list so only useful, in-scope scenarios remain.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Scenarios vs test cases, sources of scenarios, AI generation, review and pruning |
| Hands-on lab | 90 min | Scenarios for an e-commerce checkout: AI list vs human list |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain the difference between a test scenario and a test case.
2. Derive scenarios from user stories, acceptance criteria and risks.
3. Generate scenarios with AI using a structured prompt.
4. Prune an AI list: remove duplicates, out-of-scope and invented items.
5. Measure coverage by mapping scenarios to requirements.

**Before you start.** Day 8 done.

## At work: where today's skill is used

> 🏢 **At work.** Sprint planning is tomorrow and you must estimate testing for a new "gift card" feature. You need the list of situations to cover (buy, redeem, partial use, expiry, refund, fraud) before you write any detailed steps. That list of scenarios is what you build today, with AI to speed up the first draft.

## 1. Scenario vs test case

![Scenario vs test case](../images/d09-scenario-vs-case.svg)

> 💡 **In plain words:** a **scenario** is a chapter title ("Pay with an expired card"); a **test case** is the full recipe for that chapter: exact steps, data and expected result.

| | Test scenario | Test case |
| --- | --- | --- |
| What | What to test | How to test it |
| Detail | One line | Preconditions, steps, data, expected result |
| Example | Verify checkout with an empty postal code | TC-12: Steps 1-5 with exact data and the expected error message |
| Count | Few | Several per scenario |

Scenarios come first. They are quick to review with the product owner, and they make sure you cover the right things before investing in detail.

## 2. Where scenarios come from

1. **Acceptance criteria:** each criterion gives at least one positive scenario.
2. **Business rules:** each rule gives positive and negative scenarios.
3. **Test design techniques:** partitions, boundaries, decision rules and transitions (Day 3).
4. **User journeys:** end-to-end flows, including interruptions (back button, timeout).
5. **Risks:** what would hurt most if it broke (Day 1).
6. **Non-functional needs:** performance, security, accessibility, compatibility.
7. **Integration points:** payment gateway, email, inventory, other services.

Categorise scenarios so gaps are visible: positive, negative, boundary, edge, integration, non-functional.

## 3. Generating scenarios with AI

```
ROLE: You are a senior QA engineer for an e-commerce website.

CONTEXT: The user story and acceptance criteria are between <story> tags.
<story>
As a shopper, I want to check out my cart so that I can buy the items.
AC1: Checkout requires first name, last name and postal code.
AC2: The overview page shows item total, tax and total.
AC3: Clicking Finish places the order and shows a confirmation page.
AC4: Clicking Cancel on the overview returns to the product list without placing an order.
AC5: The cart is empty after the order is placed.
</story>

TASK: Write test scenarios as one-line statements starting with "Verify".
Group them under: Positive, Negative, Boundary/Edge, Navigation, Integration, Non-functional.
After each scenario add the acceptance criterion it covers (AC1..AC5) or "Risk" if it comes from risk.

CONSTRAINTS: Do not invent fields, limits or messages not in the story.
If you think a rule is missing, list it under "Questions" at the end instead.
Aim for 25 to 35 scenarios. No duplicates.
```

## 4. Reviewing and pruning AI scenarios

![Pruning AI scenarios](../images/d09-prune.svg)

> 💡 **In plain words:** AI gives you a big pile of ideas, like a brainstorm with an over-eager colleague. Your job is the editor's: remove duplicates and invented features, and add what the business actually cares about.

AI lists usually contain four kinds of problems:

| Problem | Example | Action |
| --- | --- | --- |
| Duplicate | "Verify order with valid details" and "Verify successful checkout" | Merge |
| Out of scope | "Verify payment by credit card" (the story has no payment step) | Remove or move to Questions |
| Invented rule | "Verify postal code must be 6 digits" | Remove; ask the product owner |
| Too vague | "Verify checkout works properly" | Rewrite or remove |

And one kind of gap: scenarios AI missed because they need product knowledge, for example "Verify the order is visible to the warehouse system".

### Coverage check

Map scenarios to acceptance criteria in a small matrix. Every AC must have at least one positive and one negative scenario.

| AC | Positive | Negative | Edge |
| --- | --- | --- | --- |
| AC1 | S1 | S5, S6, S7 | S12 |
| AC2 | S2 | ... | ... |

## 5. Hands-on lab: AI list vs human list (90 min)

App: Sauce Demo checkout (https://www.saucedemo.com).

### Step 1: Human list (25 min)

Without AI, write 20 or more scenarios for the checkout story in section 3, grouped by category.

### Step 2: AI list (15 min)

Run the prompt in section 3 in one AI tool. Save the output.

### Step 3: Compare (30 min)

Fill in:

| Metric | Count |
| --- | --- |
| Scenarios in my list | |
| Scenarios in AI list | |
| In both | |
| Only mine | |
| Only AI's, useful | |
| Only AI's, removed (duplicate, out of scope, invented, vague) | |

### Step 4: Merge and validate (20 min)

Build the final list. Run 5 of the scenarios on Sauce Demo to check they are realistic (for example, can you actually reach the overview page with an empty cart?).

Discuss: where was AI strong (edge cases, breadth) and where was it weak (product context, inventing rules)?

## 6. Assignment (due before Day 10)

1. Write scenarios (with AI plus review) for Sauce Demo's product sorting and cart features: at least 25 in total.
2. Build the coverage matrix for both features.
3. Write 5 "Questions" for the product owner that came out of the work.

## 7. Quiz

<details><summary>1. Give one test scenario and one matching test case title for login.</summary>

Scenario: "Verify login fails with a wrong password." Test case: "TC-LOGIN-05: Login with valid username and wrong password shows 'Username and password do not match'."

</details>

<details><summary>2. Why write scenarios before test cases?</summary>

They are quick to write and review, so you agree on coverage before spending time on detailed steps.

</details>

<details><summary>3. Name four sources of test scenarios.</summary>

Any four of: acceptance criteria, business rules, test design techniques, user journeys, risks, non-functional needs, integrations.

</details>

<details><summary>4. AI suggests "Verify payment with UPI" for a story with no payment step. What do you do?</summary>

Remove it as out of scope, or add a question to the product owner if payment might be expected.

</details>

<details><summary>5. What does a coverage matrix show?</summary>

Which scenarios cover which requirements, so you can see any requirement without tests.

</details>

## 8. Interview questions with model answers

<details><summary>1. What is the difference between a test scenario and a test case?</summary>

A scenario is a high-level one-line statement of what to test. A test case is the detailed how: preconditions, steps, test data and expected result. One scenario usually has several test cases.

</details>

<details><summary>2. How do you make sure you have enough scenarios?</summary>

I map scenarios to every acceptance criterion and business rule, apply test design techniques, add risks, integrations and non-functional needs, and review the list with the product owner and developers.

</details>

<details><summary>3. How do you use AI to write test scenarios, and what problems do you see?</summary>

I give AI the story and acceptance criteria and ask for grouped scenarios linked to criteria, with an instruction not to invent rules. The usual problems are duplicates, out-of-scope items, invented rules and vague scenarios, so I prune them and add what needs product knowledge. It usually saves me about half the time.

</details>

## 9. Recap

1. Scenarios say what to test; test cases say how.
2. Derive scenarios from criteria, rules, techniques, journeys and risks.
3. AI produces a broad list fast; ask for categories and AC links.
4. Prune duplicates, out-of-scope, invented and vague items.
5. A coverage matrix proves every requirement has tests.
