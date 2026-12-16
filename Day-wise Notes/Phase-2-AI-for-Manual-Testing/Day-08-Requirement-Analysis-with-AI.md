# Day 8: Requirement Analysis with AI

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Most bugs start in requirements, not in code. Today you learn to review a requirement like a tester, finding ambiguities, gaps and missing edge cases, and to use AI to do this faster. The output is a list of clarification questions, the most valuable document a tester can produce before development starts.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Requirement types, what makes a requirement testable, ambiguity patterns, AI-assisted review |
| Hands-on lab | 90 min | Analyse a vague requirement and produce a clarification question list |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Tell BRD, SRS, user stories and acceptance criteria apart.
2. Recognise the common patterns of ambiguous requirements.
3. Use AI to extract rules, gaps and questions from a requirement.
4. Check AI's analysis for invented assumptions.
5. Write a clear clarification question list for a product owner.

**Before you start.** Day 6 prompt library ready.

## At work: where today's skill is used

> 🏢 **At work.** The product owner writes: "Users should be able to cancel orders quickly." Cancel until when, before shipping or before delivery? Is the refund full? What does "quickly" mean? If nobody asks, the developer guesses, and you find the gap after it is built, which costs ten times more. Testers who ask these questions early are some of the most valued people on a team.

## 1. Where requirements come from

| Document | What it contains | Typical author |
| --- | --- | --- |
| BRD (Business Requirements Document) | Business goals, high-level needs | Business analyst |
| SRS / FRS (Software or Functional Requirements Specification) | Detailed system behaviour, fields, rules | Business or system analyst |
| User story + acceptance criteria | One need from a user's view, with testable conditions | Product owner |
| Designs and prototypes (Figma) | Screens, flows, messages | UX designer |
| API specification (OpenAPI) | Endpoints, fields, status codes | Developers |

In Agile teams you mostly see user stories, designs and API specs.

## 2. What makes a requirement testable

> 💡 **In plain words:** a testable requirement is one where two people would agree on pass or fail. "The page loads fast" is an opinion; "the page loads in under 2 seconds on 4G" can be checked.

A testable requirement is:

- **Clear:** one meaning only.
- **Complete:** says what happens in every case, including errors.
- **Measurable:** numbers, not adjectives ("in under 2 seconds", not "fast").
- **Consistent:** does not contradict other requirements.
- **Feasible and traceable:** can be built, and linked to a business need.

### Ambiguity patterns to hunt for

| Pattern | Example | Question to ask |
| --- | --- | --- |
| Vague adjectives | "The page should load quickly" | How many seconds, on what network? |
| Undefined limits | "Users can upload files" | What types? What maximum size? How many? |
| Missing error behaviour | "User enters a coupon code" | What if it is expired, invalid or already used? |
| Missing roles | "The report can be downloaded" | By whom? Admins only? |
| Weasel words | "etc.", "and so on", "as appropriate", "usually" | What exactly is included? |
| Unclear pronouns | "When the order is placed it sends a message" | What sends what, to whom? |
| Missing states | "User can cancel an order" | In which statuses? Shipped orders too? Is a refund automatic? |
| Time and dates | "Offer valid till Sunday" | Which time zone? Until 00:00 or 23:59? |
| Conflicts | One rule says 14-day returns, another says 30 | Which is right? |

## 3. Using AI for requirement analysis

![Requirement review flow](../images/d08-requirement-review.svg)

> 💡 **In plain words:** AI is a tireless second reader: it lists unclear words and missing cases very quickly. You still decide which questions matter, because it does not know your business.

AI is good at reading carefully and listing possibilities. It does not know your business, so it will guess. Your prompt must stop the guessing.

### A requirement-review prompt

```
ROLE: You are a senior QA analyst reviewing requirements before development.

CONTEXT: The requirement is between <req> tags. It is for an online grocery app.

TASK: Analyse it in these steps:
1. List every explicit business rule, numbered.
2. List assumptions a developer would have to make, because the requirement is silent.
3. List ambiguities and contradictions, quoting the exact words.
4. List missing edge cases and error scenarios.
5. Write clarification questions for the product owner, grouped by topic,
   each answerable in one sentence.

CONSTRAINTS: Do not invent rules. Do not answer your own questions.
If something is clear, do not ask about it.

<req>
...paste requirement...
</req>
```

### Reviewing AI's analysis

After the AI responds:

1. Check every "explicit rule" really is in the text (AI sometimes adds plausible rules).
2. Remove questions that the requirement already answers.
3. Merge duplicates and drop trivial ones.
4. Add the questions only you can ask: about your company's existing systems, past bugs, real users.
5. Rank the questions: blockers first (questions that change the design), nice-to-know last.

## 4. Hands-on lab: from vague requirement to question list (90 min)

### The requirement

> **Feature: Scheduled delivery slots**
> Customers can choose a delivery slot at checkout. Slots are available for the next few days in 2-hour windows. Popular slots fill up quickly, so customers should book early. Express delivery is available for an extra charge. If a slot is full, the customer is shown other options. Customers can change their slot later. Members get free delivery.

### Step 1: Manual review (25 min)

Without AI, list rules, ambiguities and questions. Use the pattern table in section 2.

### Step 2: AI review (25 min)

Run the prompt from section 3 in two different AI tools.

### Step 3: Compare and merge (25 min)

| Question | Found by me | Found by AI tool 1 | Found by AI tool 2 | Keep? |
| --- | --- | --- | --- | --- |

Mark any AI item that invented a rule (for example, "slots are available from 8 am to 10 pm" when the text never says so).

### Step 4: Final question list (15 min)

Produce a clean list of at most 20 questions, grouped (slots, express, changes, membership, errors), with the 5 most important marked as blockers.

Expected kinds of questions: How many days ahead is "next few days"? What are the slot hours? What is the express charge, and is it free for members too? Until when can a slot be changed, and does changing cost anything? What happens to a booked slot if the order is edited? What does "other options" mean? Is slot capacity per area?

## 5. Assignment (due before Day 9)

1. Take a real user story from your workplace (masked), or this one: "As a user, I want to reset my password so that I can access my account if I forget it." Produce rules, ambiguities and at least 12 clarification questions using AI plus your own review.
2. Record how many AI questions you kept, edited and deleted, and why.
3. Rewrite the delivery slot requirement as 3 user stories with Given-When-Then acceptance criteria, assuming sensible answers to your questions (mark your assumptions).

## 6. Quiz

<details><summary>1. Why is "the page should load quickly" not testable?</summary>

"Quickly" is not measurable. It needs a number and conditions, for example "under 2 seconds on 4G for the 90th percentile of users".

</details>

<details><summary>2. Name four ambiguity patterns.</summary>

Any four of: vague adjectives, undefined limits, missing error behaviour, missing roles, weasel words, unclear pronouns, missing states, time and date gaps, conflicts.

</details>

<details><summary>3. Why should you tell the AI not to answer its own questions?</summary>

If it answers them, it invents business rules that look like facts, and those can end up in test cases as if they were real requirements.

</details>

<details><summary>4. What is the difference between a BRD and an SRS?</summary>

A BRD describes business goals and needs at a high level. An SRS describes detailed system behaviour that developers build and testers test.

</details>

<details><summary>5. Why is requirement review a form of testing?</summary>

It is static testing: finding defects in documents before code is written, when they are cheapest to fix.

</details>

<details><summary>6. What should you add that AI cannot?</summary>

Questions based on knowledge of the company's systems, past defects, real users and business context.

</details>

## 7. Interview questions with model answers

<details><summary>1. How do you analyse requirements as a tester?</summary>

I list the explicit rules, then look for ambiguity, missing error handling, missing limits, roles and states, and conflicts. I write clarification questions for the product owner and get answers before writing test cases. I also start a traceability matrix linking requirements to tests.

</details>

<details><summary>2. How do you use AI in requirement analysis?</summary>

I give it the requirement with a structured prompt that asks for rules, assumptions, ambiguities and questions, and forbids inventing rules. Then I verify its list against the text, remove what is already answered, add context-specific questions and prioritise.

</details>

<details><summary>3. What do you do if requirements are missing or unclear and the deadline is close?</summary>

Write down my assumptions explicitly, share them with the product owner and team for quick confirmation, test the highest-risk areas first, and mark tests based on assumptions so they can be revisited.

</details>

## 8. Recap

1. Most defects start in requirements; review them before development.
2. Testable requirements are clear, complete, measurable and consistent.
3. Hunt ambiguity patterns: vague words, missing limits, errors, roles, states.
4. AI speeds up the review if told not to invent rules.
5. The output is a short, prioritised clarification question list.
