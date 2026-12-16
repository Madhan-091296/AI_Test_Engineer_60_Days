# Phase 1 Demo: Testing Basics and AI Foundations (Days 1-7)

**Scenario:** you have joined the QA team of an online store, Sauce Demo (https://www.saucedemo.com). There is no test documentation. In one live session you take the product from "never seen it" to a risk list, classified tests, designed test cases, real bug reports, and an AI prompt library, applying every Phase 1 concept on the same product.

No coding is needed. All finished artifacts are in the [artifacts](artifacts/) folder, so the instructor can show the "answer" after students try each step.

## Concept → demo map

| Day | Concept | Demo step | Artifact |
| --- | --- | --- | --- |
| 1 | Error/defect/failure, 7 principles, SDLC, STLC, risk-based thinking | Step 1 | [01-product-brief-and-risks.md](artifacts/01-product-brief-and-risks.md) |
| 2 | Levels, functional vs non-functional, smoke, sanity, regression, retesting | Step 2 | [02-test-types-classified.md](artifacts/02-test-types-classified.md) |
| 3 | EP, BVA, decision table, state transition, error guessing | Step 3 | [03-test-design.md](artifacts/03-test-design.md) |
| 4 | Bug life cycle, severity/priority, bug reports, user stories, Gherkin | Step 4 | [04-bugs-and-stories.md](artifacts/04-bugs-and-stories.md) |
| 5 | Tokens, non-determinism, hallucination, AI strengths and limits | Step 5 | [05-ai-tool-comparison.md](artifacts/05-ai-tool-comparison.md) |
| 6 | RCTFC prompts, few-shot, step-by-step, templates | Step 6 | [06-prompt-library.md](artifacts/06-prompt-library.md) |
| 7 | Data privacy, masking, verification, bias, prompt injection | Step 7 | [07-responsible-ai-checklist.md](artifacts/07-responsible-ai-checklist.md) |

## Live demo steps (about 2.5 hours, or split across the phase)

### Step 1: Meet the product and find the risks (Day 1, 23 min)

1. Open https://www.saucedemo.com. Log in as `standard_user` / `secret_sauce`. Shop like a customer: sort, add to cart, check out, log out.
2. Log in as `problem_user`. Ask the class: "What is different?" (wrong images, sorting does nothing, some buttons do not work).
3. Point out the **error → defect → failure** chain using a `problem_user` bug: a developer's mistake (error) left wrong code (defect) that shows dog pictures instead of products (failure).
4. Map the features, then build the risk list together. Show the finished list in artifact 01.
5. Ask: "Which STLC phase are we in?" (requirement analysis and test planning).

**Say:** testing starts with understanding the product and its risks, not with test cases.

### Step 2: Name the tests (Day 2, 14 min)

Take 10 scenarios from artifact 02 and ask students to call out level, functional or non-functional, and type. Then do the release-checks story live: "A new build arrives with a fix for the cart badge bug. What do we run first? (smoke) Then? (retest the bug) Then? (regression around cart and checkout)".

### Step 3: Design tests with techniques (Day 3, 28 min)

Use the checkout information form (first name, last name, postal code) and the login lockout rule from the product brief.

1. **EP and BVA** on the postal code (the brief says 3 to 10 characters): show the partitions and boundary values, then try them on the real site. Surprise: Sauce Demo accepts almost anything. Ask: "Is that a bug or a missing requirement?" This is a real tester conversation.
2. **Decision table** for the discount rule in the brief (member, order over $50, coupon).
3. **State transition** for the lockout rule.
4. **Error guessing** live: double-click "Finish", press Back after the order, refresh on the overview page.

### Step 4: Raise real bugs (Day 4, 23 min)

1. Reproduce 3 bugs with `problem_user` live.
2. Write one bug report together using the template in artifact 04. Show a bad version first ("cart broken!!") and improve it.
3. Set severity and priority, and argue one disagreement (e.g. wrong product images: severity Major, priority?).
4. Show the user story and Given-When-Then acceptance criteria for checkout in artifact 04, and the defect life cycle using one of the bugs.

### Step 5: How AI behaves (Day 5, 14 min)

Ask the same question in two AI tools and twice in the same tool, live:
"List the boundary values for a postal code field that accepts 3 to 10 characters."
Compare answers. Then ask: "Write a Selenium Python script to log in to saucedemo" and look for old `find_element_by_id` syntax (a sign of outdated knowledge). Record results in the artifact 05 table.

### Step 6: Prompt engineering (Day 6, 18 min)

1. Run the weak prompt "Write test cases for checkout" and show the generic output.
2. Run the RCTFC prompt from artifact 06 and compare. Point at the line "list unclear points as questions instead of assuming".
3. Show a few-shot prompt and a step-by-step prompt from the library.

### Step 7: Responsible use (Day 7, 14 min)

1. Show a "production log" with fake customer data (artifact 07). Ask: "Can we paste this into ChatGPT?" Mask it live.
2. Show the prompt injection example: a review that contains instructions; summarise it with AI and see if it obeys.
3. Walk through the verification checklist on the AI test cases from Step 6.

## Break it on purpose

- Paste the unmasked log into the "approved tool" exercise and have students find every piece of personal data you forgot to mask.
- Hand out a bug report with 5 deliberate problems (no environment, two bugs in one, opinion words, no expected result, vague title) and have students fix it.

## Student exercises (make it your own)

1. Repeat Steps 1 to 4 for a different demo site: https://automationexercise.com or https://demoblaze.com.
2. Add 10 more risks and 5 more bug reports for Sauce Demo using `error_user` and `visual_user`.
3. Build your own prompt library of at least 10 prompts and test each in two AI tools.
