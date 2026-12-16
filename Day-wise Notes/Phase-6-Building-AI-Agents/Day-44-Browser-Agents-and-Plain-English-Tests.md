# Day 44: Browser Agents and Plain-English Tests

AI Test Engineer Course · Phase 6: Building AI Agents

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

What if test cases written in plain English could run by themselves? Today you build a runner where an agent reads English test steps, turns them into Playwright actions, checks the expected result, and writes a pass/fail report with logs. You also add self-healing locators: when a locator breaks, an LLM suggests a replacement. Then you discuss honestly where this works and where it does not.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Plain-English testing, browser agents, self-healing locators, reliability; Playwright Test Agents (planner, generator, healer) |
| Hands-on lab | 105 min | Run English test cases end to end; add self-healing; go from a user story to a reviewed E2E suite with Playwright Test Agents |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain how plain-English test runners and browser agents work.
2. Build an agent that executes English steps with assertions and a report.
3. Implement a self-healing locator with an LLM fallback, and keep it safe.
4. Measure pass rate consistency, run time and cost of agent tests.
5. Decide where agent tests belong in a test strategy.
6. Use Playwright's planner, generator and healer agents to turn a user story into a reviewed, self-healing end-to-end suite, without letting the healer hide product bugs.

**Before you start.** Days 42 and 43 done.

## At work: where today's skill is used

> 🏢 **At work.** The product owner writes acceptance tests in plain English: "Log in as a standard user, add the backpack, check out, and confirm the order." Instead of a tester translating each one into code, an AI agent runs them in a real browser. When a button's id changes, a healer suggests the fix. You stay in charge: you review every plan, test and fix before it is used.

## 1. Plain-English tests

> 💡 **In plain words:** a plain-English test is giving a new colleague written instructions instead of a script. They work out how to follow them on the screen; you check that they reached the right result.

```
Test: Checkout requires a postal code
1. Open https://www.saucedemo.com
2. Log in as standard_user with password secret_sauce
3. Add "Sauce Labs Backpack" to the cart
4. Open the cart and click Checkout
5. Enter first name "Asha" and last name "Rao", leave postal code empty, click Continue
Expected: the error "Error: Postal Code is required" is shown
```

A browser agent reads this, observes the page, decides each action, and judges the expected result. Commercial tools (testRigor, mabl, Functionize and others) and open-source projects (for example Browser Use and Stagehand) work on this idea, and Playwright MCP (Day 43) lets general AI clients do it.

**Benefits:** anyone can write tests; no locators to maintain; tolerant of small UI changes.

**Costs and risks:**

| Concern | Why |
| --- | --- |
| Determinism | The agent may take a different path each run, or judge the same result differently |
| False passes | It may "see" success that did not happen, or interpret the expected result loosely |
| Speed | Each step is an LLM call: seconds per step instead of milliseconds |
| Cost | Tokens for every step and page snapshot, on every run |
| Debugging | Failures are harder to reproduce |

So you **measure** these agents like any other system under test.

## 2. Designing a reliable plain-English runner

![English runner flow](../images/d35-english-runner.svg)

1. **Deterministic checks where possible.** Let the agent act, but check the expected result with a real assertion tool (text present on the page), not only the model's opinion.
2. **Explicit verdict tool.** The agent must call `finish_test(status, reason)`; no verdict means the test is marked *error*, never *pass*.
3. **Step and time limits.** Stop runaway agents.
4. **Full logs.** Every tool call and result, plus a final screenshot.
5. **Guardrails.** Allowed sites only; no destructive actions unless the test says so.

## 3. Self-healing locators

![Self-healing locator](../images/d35-self-healing.svg)

> 💡 **In plain words:** self-healing is like a delivery driver whose address changed from "No. 12" to "Flat 12A": instead of failing, they find the right door from other clues. You must still check they knocked on the *right* door.

Scripted tests break when a locator changes (`#login-button` becomes `#btn-login`). Self-healing tries to repair this at run time:

1. Try the original locator.
2. If it fails, collect the interactive elements on the page.
3. Ask an LLM: "the element described as 'Login button' used locator `#login-button`; which of these elements is it now?"
4. **Verify** the suggested locator matches exactly one element.
5. Use it, and **log the heal for human review**, so the page object is updated properly.

Danger: a heal can silently click the *wrong* element and turn a real bug into a pass. That is why heals are logged, reviewed, and should fail the build in strict pipelines (heal, then report "passed with heal" as a warning, not a clean pass).

## 4. Playwright Test Agents: from story to suite

![Playwright Test Agents flow](../images/d33-playwright-agents.svg)

> 💡 **In plain words:** the three agents are a small team: the **planner** walks the app and writes a test plan, the **generator** turns the plan into test code, and the **healer** repairs tests that broke. You are the manager who approves each step.

Playwright (version 1.56 and later) ships three ready-made AI agents for **Playwright Test** (the TypeScript/JavaScript test runner). They run inside an AI coding tool (Claude Code, VS Code with GitHub Copilot, Codex, OpenCode) and use Playwright's own MCP server for browser and test tools.

| Agent | Input | What it does | Output |
| --- | --- | --- | --- |
| **Planner** | A story or goal + a seed test | Explores the live app in a browser; designs happy-path, negative and edge scenarios | A Markdown test plan in `specs/` |
| **Generator** | A plan scenario | Performs each step live, verifies locators and assertions, then writes the test | One `.spec.ts` per scenario, a comment per step |
| **Healer** | Failing tests | Runs and debugs them (page snapshot, console, network), edits the test, re-runs until it passes | Fixed tests, or `test.fixme()` with an explanation |

Set-up in a Playwright Test project:

```bash
npx playwright init-agents --loop=claude     # or vscode, copilot, codex, opencode
```

This creates the three agent definitions (for Claude Code: `.claude/agents/playwright-test-planner.md`, `...-generator.md`, `...-healer.md`), a `seed.spec.ts` (the starting state, for example a logged-in page) and an `.mcp.json` that connects your AI tool to `npx playwright run-test-mcp-server`.

The plan format the planner saves looks like this:

```markdown
## 2. Required fields
**Seed:** `tests/seed.spec.ts`

### 2.1 Postal code is required
**Steps:**
1. Add "Sauce Labs Backpack" to the cart, open the cart, click "Checkout"
2. Fill First Name "Asha" and Last Name "Rao", leave Zip/Postal Code empty
3. Click "Continue"
**Expected:**
- The error "Error: Postal Code is required" is shown
```

And the generator writes tests like this, one per scenario:

```ts
// spec: specs/checkout-plan.md
// seed: tests/seed.spec.ts
test.describe('Required fields', () => {
  test('Postal code is required', async ({ page }) => {
    // 1. Add "Sauce Labs Backpack" to the cart, open the cart, click "Checkout"
    await page.getByTestId('add-to-cart-sauce-labs-backpack').click();
    ...
    await expect(page.getByTestId('error')).toHaveText('Error: Postal Code is required');
  });
});
```

### Your job: review at every step

| Step | Review |
| --- | --- |
| After the planner | Every acceptance criterion covered? Invented rules (payment, coupons)? Independent scenarios? Specific expected results? |
| After the generator | Tests run? Each one fails when you break its expected value? Meaningful assertions? Good locators (`getByRole`, `getByTestId`)? Repeated steps moved to helpers? |
| After the healer | Read the diff. A changed locator is usually fine; a changed **expected result or test data** needs a human decision: test bug or product bug? |

**The healer trap.** The healer's own instructions tell it to do "the most reasonable thing possible to pass the test". If a test fails because the product is broken, a "fix" that edits the expected value turns a real bug into a green test. The only acceptable outcome for a real bug is `test.fixme()` with a comment, plus a bug report. The demo's `real-product-bug.spec.ts` shows this with `problem_user`.

### Playwright Test Agents vs the English runner

| | English runner (sections 1-3) | Playwright Test Agents |
| --- | --- | --- |
| When AI is used | On **every** test run | **Once**, to plan, generate and heal |
| What runs in CI | The agent (slow, costs tokens, varies between runs) | Ordinary Playwright tests (fast, free, deterministic) |
| Best for | Exploratory checks, very changeable UIs | Building and maintaining a regression suite |

Both work on any web application, including AI applications: a chatbot's web page is just another page to plan, generate and heal tests for.

## 5. Hands-on lab (105 min)

### Part A: The plain-English runner (`english_runner.py`) (30 min)

This reuses the Day 42 tool ideas and adds an assertion tool and a verdict tool.

```python
"""Day 44 lab: run plain-English test cases with a browser agent and write a report."""
import json
import time
from pathlib import Path
from urllib.parse import urlparse

import anthropic
from playwright.sync_api import Page, sync_playwright

MODEL = "claude-opus-5-5"
MAX_STEPS = 20
ALLOWED_HOSTS = {"www.saucedemo.com"}

SYSTEM_PROMPT = """You are a test execution agent. Execute the test steps exactly, in order, using the tools.
Rules:
- Before interacting with a new page, call list_elements to get real locators. Never guess locators.
- To check the expected result, call check_text with the exact expected text.
- Decide the verdict ONLY from tool results. If a step cannot be done, the test fails.
- Finish by calling finish_test exactly once with status "pass" or "fail" and a one-sentence reason."""

TOOLS = [
    {"name": "open_page", "description": "Open a URL. Returns title, URL and visible text.",
     "input_schema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
    {"name": "list_elements", "description": "List visible buttons, links, inputs and dropdowns with CSS locators.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "fill", "description": "Type text into the input matching a CSS locator.",
     "input_schema": {"type": "object", "properties": {"locator": {"type": "string"}, "text": {"type": "string"}},
                      "required": ["locator", "text"]}},
    {"name": "click", "description": "Click the element matching a CSS locator. Returns the new page text.",
     "input_schema": {"type": "object", "properties": {"locator": {"type": "string"}}, "required": ["locator"]}},
    {"name": "check_text", "description": "Check whether the exact text is visible on the current page. Returns true or false.",
     "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "finish_test", "description": "Record the final verdict. Call once, at the end.",
     "input_schema": {"type": "object",
                      "properties": {"status": {"type": "string", "enum": ["pass", "fail"]},
                                     "reason": {"type": "string"}},
                      "required": ["status", "reason"]}},
]

LIST_ELEMENTS_JS = """
() => Array.from(document.querySelectorAll('a, button, input, select, textarea'))
  .filter(e => e.offsetParent !== null).slice(0, 60)
  .map(e => {
    const dt = e.getAttribute('data-test');
    const locator = dt ? `[data-test="${dt}"]` : (e.id ? `#${e.id}` : e.tagName.toLowerCase());
    const label = (e.innerText || e.value || e.placeholder || '').trim();
    return {tag: e.tagName.toLowerCase(), label: label.slice(0, 50), locator};
  })
"""


def page_text(page: Page) -> str:
    return f"URL: {page.url}\n{page.inner_text('body')[:2500]}"


def run_tool(page: Page, name: str, args: dict) -> str:
    try:
        if name == "open_page":
            if urlparse(args["url"]).hostname not in ALLOWED_HOSTS:
                return "Refused: site not allowed."
            page.goto(args["url"])
            return page_text(page)
        if name == "list_elements":
            return json.dumps(page.evaluate(LIST_ELEMENTS_JS))
        if name == "fill":
            page.locator(args["locator"]).first.fill(args["text"], timeout=5000)
            return "ok"
        if name == "click":
            page.locator(args["locator"]).first.click(timeout=5000)
            page.wait_for_load_state()
            return page_text(page)
        if name == "check_text":
            return str(page.get_by_text(args["text"], exact=True).first.is_visible())
        return f"Unknown tool {name}"
    except Exception as error:
        return f"Error: {error}"


def run_test(client, browser, test_name: str, steps: str) -> dict:
    page = browser.new_page()
    messages = [{"role": "user", "content": f"Test: {test_name}\n{steps}"}]
    log, verdict = [], None
    started = time.time()
    tokens = 0
    for _ in range(MAX_STEPS):
        response = client.messages.create(model=MODEL, max_tokens=16000, system=SYSTEM_PROMPT,
                                          tools=TOOLS, messages=messages)
        tokens += response.usage.input_tokens + response.usage.output_tokens
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            break
        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            if block.name == "finish_test":
                verdict = block.input
                result = "recorded"
            else:
                result = run_tool(page, block.name, block.input)
            log.append({"tool": block.name, "input": block.input, "result": result[:200]})
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
        messages.append({"role": "user", "content": results})
        if verdict:
            break
    Path("reports").mkdir(exist_ok=True)
    page.screenshot(path=f"reports/{test_name.replace(' ', '_')}.png")
    page.close()
    return {
        "test": test_name,
        "status": verdict["status"] if verdict else "error",   # no verdict is never a pass
        "reason": verdict["reason"] if verdict else "Agent did not reach a verdict",
        "steps": len(log), "seconds": round(time.time() - started, 1), "tokens": tokens, "log": log,
    }


def main():
    tests = json.loads(Path("english_tests.json").read_text(encoding="utf-8"))
    client = anthropic.Anthropic()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        results = [run_test(client, browser, t["name"], t["steps"]) for t in tests]
        browser.close()
    Path("reports/english_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    for r in results:
        print(f"{r['status'].upper():6} {r['test']}  ({r['steps']} steps, {r['seconds']} s, {r['tokens']} tokens)")
        print(f"       {r['reason']}")


if __name__ == "__main__":
    main()
```

`english_tests.json`:

```json
[
  {"name": "Valid login",
   "steps": "1. Open https://www.saucedemo.com\n2. Log in as standard_user with password secret_sauce\nExpected: the page shows the title \"Products\""},
  {"name": "Locked out user",
   "steps": "1. Open https://www.saucedemo.com\n2. Log in as locked_out_user with password secret_sauce\nExpected: the error \"Epic sadface: Sorry, this user has been locked out.\" is shown"},
  {"name": "Add two items",
   "steps": "1. Open https://www.saucedemo.com and log in as standard_user / secret_sauce\n2. Add Sauce Labs Backpack and Sauce Labs Bike Light to the cart\n3. Open the cart\nExpected: both \"Sauce Labs Backpack\" and \"Sauce Labs Bike Light\" are listed"},
  {"name": "Postal code required",
   "steps": "1. Open https://www.saucedemo.com and log in as standard_user / secret_sauce\n2. Add Sauce Labs Backpack to the cart, open the cart, click Checkout\n3. Enter first name Asha and last name Rao, leave postal code empty, click Continue\nExpected: the error \"Error: Postal Code is required\" is shown"},
  {"name": "Deliberately wrong expectation",
   "steps": "1. Open https://www.saucedemo.com and log in as standard_user / secret_sauce\nExpected: the page title is \"Welcome to the shop\""}
]
```

The last test must **fail**. If the agent passes it, you have found a false pass.

### Part B: Self-healing locator (20 min)

```python
# healing.py
import json
import os
from datetime import datetime

import anthropic
from pydantic import BaseModel

from english_runner import LIST_ELEMENTS_JS

client = anthropic.Anthropic()


class Heal(BaseModel):
    locator: str
    reason: str


def healing_click(page, locator: str, description: str):
    """Click by locator; if it fails, ask an LLM for a replacement, verify it, log it."""
    try:
        page.locator(locator).click(timeout=3000)
        return
    except Exception:
        pass
    elements = page.evaluate(LIST_ELEMENTS_JS)
    response = client.messages.parse(
        model="claude-opus-5-5", max_tokens=4000,
        messages=[{"role": "user", "content":
                   f"The locator {locator!r} for '{description}' no longer works. "
                   f"Pick the locator of the matching element from this list, or '' if none matches:\n"
                   f"{json.dumps(elements)}"}],
        output_format=Heal,
    )
    heal = response.parsed_output
    if not heal.locator or page.locator(heal.locator).count() != 1:
        raise AssertionError(f"Could not heal locator {locator!r} for '{description}'")
    os.makedirs("reports", exist_ok=True)
    with open("reports/healing_log.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} HEALED {locator!r} -> {heal.locator!r} "
                f"({description}): {heal.reason}\n")
    page.locator(heal.locator).click()
```

Try it: in a small Playwright script, call `healing_click(page, "#btn-login", "Login button")` on the Sauce Demo login page (the real id is `login-button`). Check the healing log. Then call it with a description of an element that does not exist ("Forgot password link"). It should raise an error. If it clicks some other element instead, you have seen the danger described in section 3: note it, and discuss what extra check would prevent it (for example, comparing the healed element's label with the description).

### Part C: Playwright Test Agents, story to suite (40 min)

Use the demo project [`playwright-test-agents/`](../../Phase-wise%20Demos/Phase-6-AI-Agents/playwright-test-agents/README.md):

1. `npm install`, `npx playwright test` (6 example tests pass), then `npx playwright init-agents --loop=claude` (or your tool).
2. Give the planner `stories/US-12-checkout.md`; compare its plan with `specs/checkout-plan.md` and review it with the table in section 4.
3. Generate tests for two scenarios; run them and break each one on purpose.
4. Copy both files from `healer-practice/` into `tests/checkout/` and run the healer. Accept the locator fix; for `real-product-bug.spec.ts`, check whether the healer tried to hide the bug.

### Part D: Reliability, determinism and cost (15 min)

Run the 5 English tests 3 times. Fill in:

| Test | Run 1 | Run 2 | Run 3 | Avg steps | Avg seconds | Avg tokens |
| --- | --- | --- | --- | --- | --- | --- |

Compare with your Playwright suite for the same 5 checks: time per test, cost, and consistency. Discuss: where would you use plain-English agent tests, and where never?

## 6. Assignment (due before Day 45)

1. Add 5 more English tests, including 2 that should fail. Report any false passes or false fails over 3 runs.
2. Add a "passed with heal" status to the runner: if any heal happened during a test, the report must show it.
3. Write a one-page recommendation for your team: should plain-English agent tests be used, for what, with what guardrails?
4. Write a new user story (sorting or the cart), run planner and generator, and submit the reviewed plan, the tests, and a list of what you changed in the agents' output and why.

## 7. Quiz

<details><summary>1. Why must "no verdict" be reported as error, not pass?</summary>

Otherwise a crashed or confused agent silently produces passing tests: a false pass.

</details>

<details><summary>2. Why check the expected result with a tool instead of the model's opinion?</summary>

A real check on the page (text visible) is deterministic and grounded; the model alone can misjudge or invent a result.

</details>

<details><summary>3. What is the main danger of self-healing locators?</summary>

Healing to the wrong element, which can hide a real bug and turn a failure into a pass.

</details>

<details><summary>4. Name two ways to make self-healing safe.</summary>

Verify the new locator matches exactly one element, log every heal for review, and report heals as warnings rather than clean passes.

</details>

<details><summary>5. Why are agent tests slower and costlier than scripted tests?</summary>

Every step needs an LLM call with page context, which takes seconds and tokens; scripted tests run locally in milliseconds.

</details>

<details><summary>6. What do Playwright's planner, generator and healer agents do?</summary>

The planner explores the app and writes a Markdown test plan; the generator turns plan scenarios into Playwright tests, verifying steps live; the healer runs failing tests, debugs them and edits them until they pass or marks them `test.fixme()`.

</details>

<details><summary>7. The healer changed a test's expected text and it now passes. What do you check?</summary>

Whether the app's behaviour is correct. If the old expected text was right, the healer has hidden a product bug: revert, mark the test `test.fixme()` with a comment, and report the bug.

</details>

## 8. Interview questions with model answers

<details><summary>1. What do you think of AI tools that run tests from plain English?</summary>

Useful for quick coverage, exploratory checks and letting non-coders write tests, and they tolerate small UI changes. But they are slower, cost per run, are not fully deterministic, and can give false passes. I would measure their consistency, back verdicts with real assertions, and keep critical regression checks as scripted tests.

</details>

<details><summary>2. How does self-healing test automation work?</summary>

When a locator fails, the tool searches for the element using other attributes, history or an AI model, uses the best match, and records it. Good implementations verify the match, log the heal and let humans approve the locator update.

</details>

<details><summary>3. How would you test an AI testing tool before adopting it?</summary>

Run it on a known app with known bugs and deliberately wrong expectations; measure detection rate, false passes and false fails over several runs; check time, cost, logs and data privacy; and compare with our scripted suite.

</details>

<details><summary>4. How would you use AI to build an E2E suite from user stories?</summary>

With Playwright Test Agents: a seed test for the starting state, the planner to turn the story into a plan that I review against the acceptance criteria, the generator to create tests that I review, run and break on purpose, and the healer to repair tests after UI changes, with every change to expected results checked by a person. The generated tests run in CI as normal Playwright tests, with no AI cost per run.

</details>

## 9. Recap

1. Browser agents turn English steps into actions and verdicts.
2. Ground verdicts in real checks; no verdict means error.
3. Self-healing repairs locators, but every heal needs verification and review.
4. Measure agent tests: consistency, false passes, time and cost.
5. Agents complement scripted suites; they do not replace them.
6. Playwright Test Agents plan, generate and heal tests from a story; review each step and never let the healer hide a bug.
