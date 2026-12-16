# Day 6: Prompt Engineering for Testers

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

The quality of AI output depends mostly on the quality of your prompt. Today you learn a simple, repeatable pattern for writing prompts, plus three techniques that make answers more reliable. You will leave with a personal prompt library you will use every day from Phase 2 onwards.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | The RCTFC pattern, few-shot examples, step-by-step prompting, templates, iteration |
| Hands-on lab | 90 min | Build a prompt library of 10 QA prompts and test each one |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Write prompts using Role, Context, Task, Format and Constraints.
2. Use few-shot examples to control the style of output.
3. Use step-by-step prompting for analysis tasks.
4. Turn a good prompt into a reusable template.
5. Improve a weak prompt by iterating on its output.

**Before you start.** Day 5 is done; an AI chat tool account.

## At work: where today's skill is used

> 🏢 **At work.** Two testers ask an AI tool for login test cases. One types "write login tests" and gets ten generic cases. The other gives the role, the actual business rules, the format the team uses in TestRail and two examples; the result can be imported directly after a quick review. Same tool, very different value: the difference is the prompt.

## 1. Why prompts matter

> 💡 **In plain words:** a prompt is a brief to a very fast new colleague who knows nothing about your project. "Make a cake" gets you any cake. "A 1 kg eggless chocolate cake for 8 people, ready by 6 p.m." gets you what you need.

Compare:

> **Weak:** "Write test cases for login."

> **Strong:** "You are a senior QA engineer testing a banking web app. The login page has a customer ID (8 digits), a password (8 to 16 characters) and a CAPTCHA, and locks after 3 failed attempts. Write 15 test cases covering positive, negative, boundary and security scenarios. Return a table with columns: ID, Title, Preconditions, Steps, Expected Result, Type. Do not include performance tests."

The weak prompt gets generic tests that ignore your rules. The strong prompt gets tests about *your* login page, in a format you can paste into a test management tool.

## 2. The RCTFC pattern

![RCTFC prompt pattern](../images/d06-rctfc.svg)

> 💡 **In plain words:** RCTFC is a checklist for a good brief: who they should act as (**Role**), the background (**Context**), the job (**Task**), how to hand it back (**Format**), and the rules (**Constraints**).

| Part | What to write | Example |
| --- | --- | --- |
| **R**ole | Who the AI should act as | "You are a senior QA engineer with 10 years in e-commerce testing." |
| **C**ontext | The product, feature, rules, users | "The checkout page has a promo code field; codes are 6 uppercase letters; one code per order." |
| **T**ask | Exactly what to produce | "Write 12 test cases for the promo code field." |
| **F**ormat | The shape of the output | "A Markdown table with columns ID, Title, Steps, Expected Result, Priority." |
| **C**onstraints | Limits and rules | "Only use rules I gave you. If something is unclear, list it as a question at the end instead of assuming." |

The last constraint is the most useful line in this course: **tell the AI to ask instead of assume.** It cuts hallucinated business rules dramatically.

## 3. Few-shot prompting

> 💡 **In plain words:** showing two finished examples before asking for more, the way you show a new joiner two well-written bug reports before they write their first.

Give one to three examples of the output you want. The model copies the style, detail level and format.

```
Write test cases in exactly this style:

ID: TC-LOGIN-01
Title: Valid login with correct credentials
Preconditions: User "standard_user" exists and is active
Steps: 1. Open login page 2. Enter username 3. Enter password 4. Click Login
Expected: Inventory page opens and shows 6 products
Priority: High

Now write 8 more test cases for the same login page, covering invalid and boundary inputs.
```

Zero-shot = no examples. One-shot = one example. Few-shot = a few examples.

## 4. Step-by-step prompting

For analysis tasks, ask the model to work through steps before answering. It produces more careful results.

```
Analyse this user story for testability. Work in these steps:
1. List every business rule stated.
2. List every rule that is implied but not stated.
3. List ambiguities as questions for the product owner.
4. Only then, suggest the 5 highest-risk test scenarios.

User story: <paste here>
```

## 5. Other useful techniques

- **Delimiters:** put pasted content between clear markers, for example `<requirement> ... </requirement>` or triple quotes, so the model knows what is data and what is instruction.
- **Ask for a specific number:** "12 test cases", not "some test cases".
- **Ask for reasons:** "For each test, add one line on why it matters." This exposes weak tests.
- **Self-check:** "After the table, review your test cases against the rules above and list any rule not covered."
- **Iterate in the same chat:** "Good. Now add 5 negative cases for the date field", "Remove duplicates", "Make the steps shorter".
- **Personas for exploratory ideas:** "Think like a user who is in a hurry on a slow mobile connection."

## 6. Templates

A template is a prompt with placeholders. Save the good ones; reuse them every day.

```
ROLE: You are a senior QA engineer.
CONTEXT: Application: {{app}}. Feature: {{feature}}. Rules: {{rules}}.
TASK: Write {{n}} test cases covering positive, negative, boundary and edge cases.
FORMAT: Markdown table: ID | Title | Preconditions | Steps | Expected Result | Priority | Type.
CONSTRAINTS: Use only the rules given. List unclear points as questions at the end.
Do not invent fields, messages or limits.
```

## 7. Hands-on lab: build your prompt library (90 min)

### Step 1: Write the prompts (45 min)

Create `prompt-library.md` with one template for each task below. Use RCTFC for every one.

1. Generate test scenarios from a user story.
2. Generate detailed test cases from scenarios.
3. Find ambiguities in a requirement.
4. Generate boundary values for a list of fields.
5. Generate test data (valid, invalid, edge) as CSV.
6. Turn rough notes into a bug report.
7. Suggest severity and priority for a bug, with reasons.
8. Explain an error message or stack trace.
9. Write a test summary report from numbers.
10. Review a list of test cases for gaps and duplicates.

### Step 2: Test each prompt (35 min)

Run each template on Sauce Demo's checkout (rules: first name, last name and postal code are required; the overview shows item total, tax and total; "Finish" completes the order). For each, note:

| Prompt | Output usable as is? | What was wrong? | What I changed in the prompt |
| --- | --- | --- | --- |

### Step 3: Before and after (10 min)

Pick your weakest prompt, improve it twice, and keep all three versions. This shows the value of iteration.

## 8. Assignment (due before Day 7)

1. Complete all 10 templates and test each at least twice.
2. Write a weak and a strong prompt for "test the search feature of an online bookstore", and paste both outputs side by side with 3 differences you noticed.
3. Add 2 templates of your own for tasks from your current or past job.

## 9. Quiz

<details><summary>1. What does RCTFC stand for?</summary>

Role, Context, Task, Format, Constraints.

</details>

<details><summary>2. What is few-shot prompting?</summary>

Giving the model a few examples of the desired output so it copies the format, style and detail level.

</details>

<details><summary>3. Which constraint most reduces invented business rules?</summary>

Telling the AI to use only the rules given and to list unclear points as questions instead of assuming.

</details>

<details><summary>4. Why use delimiters around pasted content?</summary>

So the model can clearly separate the content (data) from your instructions, and does not treat text inside the document as instructions.

</details>

<details><summary>5. When is step-by-step prompting most useful?</summary>

For analysis and reasoning tasks: reviewing requirements, finding root causes, prioritising risks.

</details>

<details><summary>6. Why ask for a specific number of test cases?</summary>

It controls the output size and makes the result predictable and comparable between runs and tools.

</details>

<details><summary>7. The AI's test cases are too generic. Name two fixes.</summary>

Add more context (real fields, rules, limits, users) and add a few-shot example of a good, specific test case.

</details>

<details><summary>8. What is a prompt template?</summary>

A reusable prompt with placeholders that you fill in for each new feature or task.

</details>

## 10. Interview questions with model answers

<details><summary>1. How do you write effective prompts for testing tasks?</summary>

I give a role, the context of the feature and its rules, a precise task with a number, an exact output format, and constraints such as "use only these rules and list questions instead of assuming". I add a few-shot example when I need a specific style, and iterate on the output.

</details>

<details><summary>2. How do you make sure AI-generated test cases are correct?</summary>

I give it the real requirements, tell it not to invent rules, then review every case against the requirement, check coverage with EP, BVA and decision tables, remove duplicates and out-of-scope items, and add what it missed.

</details>

<details><summary>3. What is prompt engineering?</summary>

Designing the input to an AI model so its output is accurate, relevant and in the format you need. For testers it means repeatable prompts that turn requirements into scenarios, cases, data and reports.

</details>

<details><summary>4. Do you maintain reusable prompts?</summary>

Yes, a prompt library of templates for common QA tasks, improved over time and shared with the team so everyone gets consistent output.

</details>

## 11. Recap

1. A good prompt has Role, Context, Task, Format and Constraints.
2. Tell the AI to ask instead of assume.
3. Examples (few-shot) control style better than descriptions.
4. Step-by-step prompting improves analysis tasks.
5. Save your best prompts as templates and keep improving them.
