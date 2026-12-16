# 06 · Prompt library for QA (Day 6)

Replace `{{...}}` placeholders. Every template follows **R**ole, **C**ontext, **T**ask, **F**ormat, **C**onstraints.

## Weak vs strong (show both live)

**Weak:** `Write test cases for checkout.`

**Strong:**

```
ROLE: You are a senior QA engineer testing an e-commerce website.
CONTEXT: Checkout has 3 steps. Step 1: first name, last name, postal code (all required;
postal code 3-10 characters, letters, digits, spaces). Step 2: overview with item total, 8% tax and total.
Step 3: Finish shows "Thank you for your order!" and empties the cart. Cancel returns to the cart.
TASK: Write 12 test cases covering positive, negative, boundary and edge cases.
FORMAT: Markdown table: ID | Title | Preconditions | Steps | Expected Result | Type.
CONSTRAINTS: Use only the rules above. Do not invent payment steps, coupons or messages.
List anything unclear as questions after the table.
```

## Templates

### T1 · Scenarios from a user story

```
ROLE: Senior QA engineer.
CONTEXT: <story>{{user story and acceptance criteria}}</story>
TASK: Write {{n}} one-line test scenarios starting with "Verify", grouped as Positive, Negative,
Boundary/Edge, Non-functional. After each, add the acceptance criterion it covers.
CONSTRAINTS: No invented rules. Unclear points go under "Questions".
```

### T2 · Few-shot test cases (copies your style)

```
Write test cases in exactly this style:

ID: TC-LOGIN-01
Title: Valid login with correct credentials
Preconditions: User standard_user exists
Steps: 1. Open login page 2. Enter username 3. Enter password 4. Click Login
Expected: Inventory page opens with title "Products"
Type: Positive

Now write 8 more for the same login page, covering invalid, locked and empty inputs.
```

### T3 · Step-by-step requirement review

```
Analyse this requirement in steps:
1. List every explicit rule.  2. List what a developer would have to assume.
3. Quote ambiguous words.  4. Only then, list 5 highest-risk scenarios.
<req>{{requirement}}</req>
```

### T4 · Boundary values

```
For each field below, list equivalence partitions and 3-value boundary values in a table
(Field | Partition | Example | Valid?). Fields: {{field: rule}}. Use only the given rules.
```

### T5 · Bug report from notes

```
Turn my notes into a bug report: Title (what, where, condition), Environment, Preconditions,
Steps, Expected, Actual, Severity with a one-line reason. Use ONLY facts in my notes;
write [TO FILL: ...] where information is missing.
NOTES: """{{notes}}"""
```

### T6 · Review AI test cases

```
Review these test cases against the requirement. List: rules not covered, duplicates,
invented rules, vague expected results. Do not rewrite them.
<req>{{requirement}}</req> <tests>{{test cases}}</tests>
```

## Prompt test log (fill in)

| Template | Tool | Usable as is? | What I changed |
| --- | --- | --- | --- |
| T1 | | | |
| T2 | | | |
