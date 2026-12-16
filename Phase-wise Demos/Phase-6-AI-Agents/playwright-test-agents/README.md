# Playwright Test Agents: from user story to a self-healing E2E suite (Day 33)

Playwright (1.56 and later; this demo uses 1.66) ships three AI agent definitions that work inside an AI coding tool such as Claude Code, VS Code with GitHub Copilot, Codex or OpenCode:

| Agent | Input | What it does | Output |
| --- | --- | --- | --- |
| **Planner** | A story or goal + the seed test | Explores the live app in a real browser and designs scenarios (happy path, negative, edge) | A Markdown test plan in `specs/` |
| **Generator** | A plan scenario | Performs every step live in the browser, verifies locators and assertions, then writes the test | One `.spec.ts` per scenario in `tests/` |
| **Healer** | Failing tests | Runs and debugs them (snapshot, console, network), edits the test, re-runs until green | Fixed tests, or `test.fixme()` with an explanation |

They use Playwright's own MCP server (`npx playwright run-test-mcp-server`) for their browser and test tools. They work on **any web application**, normal or AI (a chatbot UI is just another page).

```
US-12 story ─▶ PLANNER ─▶ specs/checkout-plan.md ─▶ (you review) ─▶ GENERATOR ─▶ tests/checkout/*.spec.ts
                                                                            │
                         you review + run  ◀── HEALER fixes failures ◀──────┘
```

## What is in this folder

| Path | Purpose |
| --- | --- |
| `stories/US-12-checkout.md` | The user story with acceptance criteria: the input you give the planner |
| `tests/seed.spec.ts` | The seed: logs in, so every agent starts from the Products page |
| `specs/checkout-plan.md` | An **example** plan in the planner's format, reviewed by a tester |
| `tests/checkout/*.spec.ts` | **Example** tests in the generator's style (6 tests, all passing on the live site) |
| `tests/helpers.ts` | Shared steps extracted while reviewing the generated tests |
| `healer-practice/broken-locators.spec.ts` | Breaks because the "app changed": the healer should fix it |
| `healer-practice/real-product-bug.spec.ts` | **The trap:** correct test, real product bug. The healer must not "fix" it |

## Setup

```bash
cd "Phase-wise Demos/Phase-6-AI-Agents/playwright-test-agents"
npm install
npx playwright install chromium
npx playwright test                         # 6 example tests should pass
```

Generate the agent definitions for your AI tool (they are regenerated per Playwright version, so they are not committed here):

```bash
npx playwright init-agents --loop=claude    # Claude Code: .claude/agents/*.md + .mcp.json
npx playwright init-agents --loop=vscode    # VS Code / GitHub Copilot
# other loops: copilot, codex, opencode
```

## The workflow, step by step

### 1. Plan from the story

In your AI tool, call the planner, for example in Claude Code:

> Use the playwright-test-planner agent. Read stories/US-12-checkout.md and create a test plan for it in specs/. Use tests/seed.spec.ts as the starting state.

It opens a browser, logs in through the seed, explores the cart and checkout, and saves a plan. **Review the plan before generating anything**, exactly as on Day 9:

- Does every acceptance criterion have at least one scenario?
- Did it invent rules (payment steps, coupon codes) that the app or story does not have?
- Are scenarios independent, with specific expected results?
- Add, remove or edit scenarios. The plan is now your test design document.

### 2. Generate tests from the plan

> Use the playwright-test-generator agent to generate tests for all scenarios in specs/checkout-plan.md.

It replays each step in the real browser, then writes one test per scenario with a comment per step. Then **review the generated tests** (Day 21 checklist):

- Run them: `npx playwright test`.
- Break each one on purpose (change an expected text) and confirm it fails.
- Check assertions are meaningful (an exact total, not just "page loaded").
- Move repeated steps into helpers, as in `tests/helpers.ts`.
- Check locators: prefer `getByRole`, `getByPlaceholder`, `getByTestId` over long CSS.

### 3. Heal failing tests

Copy `healer-practice/broken-locators.spec.ts` into `tests/checkout/` (change the import to `'../helpers'`), then:

> Use the playwright-test-healer agent to fix the failing tests.

It runs the test, sees the timeout, takes a snapshot, finds the real `data-test` locators, edits the file and re-runs until it passes. Read the diff before accepting it.

### 4. The trap: never let the healer hide a product bug

Copy `healer-practice/real-product-bug.spec.ts` in the same way and run the healer again. The test is right: `problem_user` cannot get past the checkout form, because the Last Name field does not keep text. The healer's instructions tell it to make tests pass, so it may:

- change the expected title to "Checkout: Your Information" (hides the bug), or
- switch the user to `standard_user` (tests something else), or
- mark it `test.fixme()` with a comment (acceptable, if you also raise a bug).

Only the third outcome is acceptable. **Rule for the team:** every healer change to an expected value or test data needs a human to confirm whether it is a test fix or a product bug.

## When to use the agents, and when not

| Use them for | Be careful with |
| --- | --- |
| A first draft of plans and tests for a new feature | Accepting plans without checking them against the story |
| Exploring an unfamiliar app quickly | Weak or missing assertions in generated tests |
| Repairing tests after UI changes (locators, labels) | Healer "fixes" that change expected results |
| Any web app, including AI chat UIs | Cost and time: each step is an AI call; generated tests themselves run at normal speed with no AI |

Compare with the course's own tools: the Day 33 English runner calls the AI on **every run**; the Playwright agents use AI **once** to produce ordinary Playwright tests that then run fast and free in CI.

## Exercises

1. Write a new story (sorting products, or the cart) in `stories/`, run planner → generator, and review both outputs with the checklists above.
2. Point the planner at another app you are allowed to test (for example https://demo.playwright.dev/todomvc) with a short story.
3. Run the healer on both practice files and write down what it changed and whether you would accept each change.
4. Add the generated suite to the Day 42 CI pipeline (`npx playwright test` in a GitHub Actions job).
