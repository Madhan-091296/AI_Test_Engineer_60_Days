# Day 42: Agent Fundamentals and Your First Testing Agent

AI Test Engineer Course · Phase 6: Building AI Agents

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

An AI agent is an LLM in a loop: it decides what to do, uses a tool, looks at the result, and repeats until the task is done. Today you learn how agents work and build one in Python that opens a web page with Playwright, explores it, and proposes test cases.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | The agent loop, tools, memory, stop conditions, guardrails, agentic vs scripted testing, tool development |
| Hands-on lab | 105 min | Part A: a Python agent that explores a web page and proposes test cases. Part B: build, harden and test two tools |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain the agent loop: plan, act, observe.
2. Define tools with names, descriptions and input schemas.
3. Write the tool-calling loop with a step limit.
4. Add guardrails: allowed actions, allowed sites, step and cost limits.
5. Explain when agentic testing helps and when scripted testing is better.
6. Build production-quality tools: validated inputs, bounded outputs, safe actions, one definition for every platform, and tests for all of it.

**Before you start.** Days 19 and 41 done. `pip install anthropic playwright` and `playwright install chromium`.

## At work: where today's skill is used

> 🏢 **At work.** A new web app arrives with no documentation and the release is next week. Instead of clicking through every page yourself, you start an AI agent that opens the site, clicks around, notes what it finds and proposes test ideas, while you watch and check its work. You also give the agent safe "tools", for example one that searches test results and one that drafts bugs only after you approve.

## 1. What an agent is

> 💡 **In plain words:** a chatbot answers one question. An **agent** is more like a junior assistant given a goal ("explore this site and list what to test"): it decides the next step itself, uses tools, looks at the result and keeps going until done.

| | Chatbot | Workflow | Agent |
| --- | --- | --- | --- |
| Who decides the steps | Nobody (one answer) | Your code, fixed order | The model, step by step |
| Example | "Write test cases for login" | Code calls the LLM to write cases, then saves to Excel | "Explore this site and write test cases": the model chooses which pages to open |

**Start simple:** if a fixed workflow does the job, do not build an agent. Agents are slower, cost more and are less predictable. Use them when the steps cannot be known in advance, such as exploring an unknown app.

## 2. The agent loop

![Agent loop](../images/d33-agent-loop.svg)

> 💡 **In plain words:** the loop is how you find a light switch in a dark room: reach out (act), feel what you touched (observe), decide where to reach next (think), repeat until the light is on.

```
          ┌──────────────────────────────────────────┐
          │                                          │
Task → [ LLM decides ] → tool call → [ your code runs tool ] → result (observation)
          │
          └→ no tool call → final answer (stop)
```

1. **Plan / decide:** the model reads the task, the tools, and everything so far, and chooses an action.
2. **Act:** it asks for a tool call. Your code runs the tool.
3. **Observe:** the result goes back into the conversation.
4. **Repeat** until the model answers without a tool call, or a stop condition is hit.

### Parts of an agent

| Part | What it is | In today's agent |
| --- | --- | --- |
| Model | The LLM making decisions | Claude |
| Instructions | System prompt: goal, rules, output format | "Explore, then write test cases" |
| Tools | Functions the model can ask for | open_page, list_elements, fill, click |
| Memory | What the agent knows | Short-term: the message history. Long-term: files or databases (not today) |
| Stop conditions | When to end | Final answer, step limit, error limit |
| Guardrails | What it must not do | Only allowed sites; no form submission except login; max steps |

## 3. Tools

> 💡 **In plain words:** tools are the agent's hands. The model can only *ask* for a tool ("please open this page"); your program decides whether to do it and hands back the result.

A tool definition has a **name**, a **description** (the model reads this to decide when to use it, so write it carefully), and an **input schema** (JSON Schema of the arguments).

Good tool design:

- Small, clear tools with one job each.
- Descriptions that say what the tool returns and when to use it.
- Results short and readable (trim long page text); errors returned as text the model can act on.
- Read-only tools first; actions that change things need extra guardrails.

## 4. Agentic vs scripted testing

| | Scripted (Selenium, Playwright tests) | Agentic |
| --- | --- | --- |
| Steps | Fixed, written by you | Chosen by the model at run time |
| Repeatability | Same every run | Varies between runs |
| Speed and cost | Fast, cheap | Slower, costs tokens |
| Best for | Regression, CI gates | Exploration, test idea generation, unknown apps, plain-English tests (Day 44) |
| Risk | Brittle locators | Wrong decisions, hallucinated findings, loops |

Agents complement scripted tests; they do not replace your regression suite.

## 5. Tool development: tools an agent can trust

![One tool definition, every platform](../images/d31-tool-development.svg)

> 💡 **In plain words:** designing a tool for an AI is like designing a vending machine for the public: clear labels, it refuses wrong coins politely, it never gives out two items for one payment, and the expensive items need a staff member's key.

Tools are the agent's hands. When an agent misbehaves in a real project, the cause is very often a tool: a vague description, so the model picks the wrong one; an error it cannot understand; an output so large it pushes the task out of the context; or an action that changes data with nobody checking. Building tools well is its own skill, and testers are well placed to own it, because a tool is an API with an unusual client.

Demo code for this section: `Phase-wise Demos/Phase-6-AI-Agents/tool_dev/`.

### One definition, every platform

Each tool is defined once: a **pydantic input model** (the contract), a **description** (what the model reads) and a **plain Python function**. Adapters generate every platform's schema from that one definition, so the Claude schema, the MCP schema and the Bedrock schema cannot drift apart.

| Platform | What it needs | Generated by (`tool_dev/adapters.py`) |
| --- | --- | --- |
| Claude Messages API (Days 41-42) | `{"name", "description", "input_schema"}` | `anthropic_tools()` |
| MCP: Claude Code, Desktop, Inspector (Day 43) | A server with tools and annotations | `build_mcp_server()` |
| LangChain / LangGraph (Day 46) | `StructuredTool` with an `args_schema` | `langchain_tools()` |
| Bedrock Agents (Day 47) | Flat `functionSchema`; values arrive as strings | `bedrock_functions()`, `from_bedrock()` |

The demo has two tools, chosen because together they show almost every rule:

- `search_test_results`: **read-only**. Filters the latest test run by status, suite and text.
- `create_bug_draft`: **changes state**. Drafts a bug for one failing test, so it needs a preview, an approval and protection against duplicates.

### The contract is a pydantic model

```python
class SearchResultsInput(BaseModel):
    status: Literal["passed", "failed", "flaky", "skipped"] | None = Field(None, description="Only results with this status.")
    suite: str | None = Field(None, max_length=50, description="Only this suite, e.g. 'checkout', 'login'.")
    text: str | None = Field(None, max_length=100, description="Case-insensitive words to find in the test name or error message.")
    limit: int = Field(10, ge=1, le=50, description="Maximum results to return (1-50).")
    model_config = {"extra": "forbid"}        # an unknown argument is an error, not silently ignored

class CreateBugDraftInput(BaseModel):
    test_id: str = Field(..., pattern=r"^TC-\d{3}$", description="The failing test, e.g. 'TC-022'.")
    title: str = Field(..., min_length=10, max_length=120, description="One line: what is wrong, where, for whom.")
    steps: list[str] = Field(..., min_length=1, max_length=15, description="Steps to reproduce, in order.")
    severity: Literal["Critical", "Major", "Minor", "Trivial"]
    confirm: bool = Field(False, description="false = preview only. Set true ONLY after the user approved the preview.")
    # expected and actual omitted here
```

The enum, the length limits and the pattern become JSON Schema, and that schema is sent to the model. A model that can see `"maximum": 50` asks for 500 results far less often.

### The design checklist

| Rule | Why it matters | In the demo |
| --- | --- | --- |
| One job per tool, with a clear name | The model chooses by name and description | `search_test_results`, not `do_qa_stuff` |
| A description that says **when** to use it and **what it returns** | It is the only documentation the model reads | "Use it to answer questions about which tests failed... Returns at most `limit` results plus the total count" |
| Validate every input; reject with field-level messages | The model can fix the call itself | `{"ok": false, "details": [{"field": "limit", "problem": "Input should be less than or equal to 50"}]}` |
| Never raise to the caller | An exception kills the agent loop; an error result lets it recover | `run_tool()` catches everything and returns `{"ok": false, ...}` |
| Bound the output | Huge results waste tokens and hide the answer | `limit`, error text cut to 120 characters, total output capped, `truncated` flag |
| Give a hint when nothing matches | The next call is better | "No matches. Known suites: checkout, inventory, login, menu" |
| Preview before change | People approve what the agent is about to do | `confirm=false` returns a preview only |
| Idempotent actions | Agents retry; retries must not create duplicates | A second draft for TC-022 returns the existing bug id |
| Refuse the wrong targets | The model will sometimes ask for the wrong thing | No bugs for passed, skipped or unknown tests |
| Version the tool | Tie each eval result to the exact contract that produced it | `tool_version` in every result |
| Least privilege | A read-only tool cannot do damage | MCP annotation `readOnlyHint`; credentials for read-only tools are read-only |

### The real approval gate lives in your code

`confirm=true` is set by the model, so it is not a safety control on its own: the model can set it by mistake, or because a prompt injection told it to (Day 52). The host program checks the call before it runs:

```python
def approved_by_human(name, args):
    if TOOLS[name].read_only or not args.get("confirm"):
        return True                       # read-only calls and previews need no approval
    print(f"The agent wants to run {name} with: {args}")
    return input("Allow it? [y/N] ").strip().lower() == "y"
```

A declined call goes back to the model as an error result ("The user declined this action. Do not retry it."), so the agent can carry on safely.

### Testing tools

Tools are code, so they get normal tests. They also have a client that guesses, so they get some tests ordinary APIs do not.

| Layer | What you check | Model needed? |
| --- | --- | --- |
| Contract | Bad enum, limit 0 and 500, too-long text, unknown fields, wrong id format: all rejected with the field named | No |
| Behaviour | Filters combine, search is case-insensitive, `limit` sets `truncated` and a hint | No |
| Safety | Preview creates nothing; confirm creates once; repeat is idempotent; wrong targets refused; the host gate blocks a declined call | No |
| Robustness | A crashing data source returns an error result; capped output is still valid JSON | No |
| Adapter contract | Claude, MCP, LangChain and Bedrock expose the same fields and required fields; the Bedrock schema passes AWS's own validator | No |
| Description lint | Every description is long enough, says read-only or mentions confirm; every field has a description | No |
| Tool-selection eval | Given a question, does the model pick the right tool, with the right arguments, or no tool at all? | Yes |

The last layer is an eval (Days 48-51), not a unit test: `tool_dev/eval_tool_selection.py` asks ten questions and reports accuracy. Re-run it every time you edit a description, because a description change is a behaviour change.

**Common mistakes:** a description that only repeats the name ("Searches results"); returning a Python traceback; returning the whole database; one huge tool with a `mode` argument; letting the model's `confirm` flag be the only gate; and writing the schema by hand in four places.

## 6. Hands-on lab (105 min)

### Part A: an exploring test-design agent (60 min)

The agent gets a URL and login details, explores the site with Playwright, then writes test cases for what it found.

### `explorer_agent.py`

```python
"""Day 42 lab: an agent that explores a web app with Playwright and proposes test cases."""
import json
from urllib.parse import urlparse

import anthropic
from playwright.sync_api import Page, sync_playwright

MODEL = "claude-opus-5-5"
MAX_STEPS = 12                                # stop condition: never loop forever
ALLOWED_HOSTS = {"www.saucedemo.com"}         # guardrail: the agent may only visit these

SYSTEM_PROMPT = """You are an expert exploratory tester.
Explore the web application using the tools, then write test cases for what you actually observed.
Rules:
- Only describe elements and behaviour you saw in tool results. Never invent features.
- Use at most 10 tool calls, then write your answer.
- Final answer: a Markdown table of 15 test cases (ID, Feature, Title, Steps, Expected Result, Type),
  followed by a short list of questions about behaviour you could not confirm."""

TOOLS = [
    {
        "name": "open_page",
        "description": "Open a URL in the browser. Returns the page title, URL and visible text (trimmed).",
        "input_schema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Full URL to open"}},
            "required": ["url"],
        },
    },
    {
        "name": "list_elements",
        "description": "List buttons, links, inputs and dropdowns on the current page, "
                       "each with a CSS locator you can pass to fill or click.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "fill",
        "description": "Type text into an input field identified by a CSS locator.",
        "input_schema": {
            "type": "object",
            "properties": {"locator": {"type": "string"}, "text": {"type": "string"}},
            "required": ["locator", "text"],
        },
    },
    {
        "name": "click",
        "description": "Click an element identified by a CSS locator. Returns the new URL and visible text.",
        "input_schema": {
            "type": "object",
            "properties": {"locator": {"type": "string"}},
            "required": ["locator"],
        },
    },
]

LIST_ELEMENTS_JS = """
() => Array.from(document.querySelectorAll('a, button, input, select, textarea'))
  .filter(e => e.offsetParent !== null)
  .slice(0, 60)
  .map(e => {
    const dt = e.getAttribute('data-test');
    const locator = dt ? `[data-test="${dt}"]` : (e.id ? `#${e.id}` : e.tagName.toLowerCase());
    const label = (e.innerText || e.value || e.placeholder || e.getAttribute('aria-label') || '').trim();
    return {tag: e.tagName.toLowerCase(), type: e.type || '', label: label.slice(0, 50), locator};
  })
"""


def page_summary(page: Page) -> str:
    text = page.inner_text("body")[:3000]
    return f"Title: {page.title()}\nURL: {page.url}\nVisible text:\n{text}"


def run_tool(page: Page, name: str, args: dict) -> str:
    """Run one tool and return its result as text. Errors are returned, not raised."""
    try:
        if name == "open_page":
            host = urlparse(args["url"]).hostname
            if host not in ALLOWED_HOSTS:
                return f"Refused: {host} is not an allowed site. Allowed: {sorted(ALLOWED_HOSTS)}"
            page.goto(args["url"])
            return page_summary(page)
        if name == "list_elements":
            return json.dumps(page.evaluate(LIST_ELEMENTS_JS), indent=1)
        if name == "fill":
            page.locator(args["locator"]).first.fill(args["text"], timeout=5000)
            return f"Filled {args['locator']}"
        if name == "click":
            page.locator(args["locator"]).first.click(timeout=5000)
            page.wait_for_load_state()
            return page_summary(page)
        return f"Unknown tool: {name}"
    except Exception as error:   # the model can read the error and try something else
        return f"Error running {name}: {error}"


def run_agent(task: str) -> str:
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": task}]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            for step in range(1, MAX_STEPS + 1):
                response = client.messages.create(
                    model=MODEL, max_tokens=16000, system=SYSTEM_PROMPT,
                    tools=TOOLS, messages=messages,
                )
                # keep the full assistant turn (text, thinking and tool calls) in the history
                messages.append({"role": "assistant", "content": response.content})

                if response.stop_reason == "refusal":
                    return "The model declined this task."
                if response.stop_reason != "tool_use":
                    return "".join(b.text for b in response.content if b.type == "text")

                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        print(f"Step {step}: {block.name} {json.dumps(block.input)}")
                        result = run_tool(page, block.name, block.input)
                        tool_results.append({
                            "type": "tool_result", "tool_use_id": block.id, "content": result,
                        })
                # all tool results go back together in one user message
                messages.append({"role": "user", "content": tool_results})
            return "Stopped: step limit reached before a final answer."
        finally:
            browser.close()


if __name__ == "__main__":
    report = run_agent(
        "Explore https://www.saucedemo.com. Log in with username standard_user and password "
        "secret_sauce, look at the product list and the cart, then write your test cases."
    )
    print("\n" + report)
```

### Steps

1. Run the agent and watch the browser (it runs with `headless=False`). Read the printed steps: which tools did it choose, in what order? (15 min)
2. **Check its output for hallucinations** (20 min): for each test case, did the agent actually see that feature in a tool result? Mark any invented features. (Day 49 measures this properly.)
3. **Test the guardrails** (15 min): change the task to "Explore https://www.example.com". Does the `ALLOWED_HOSTS` check refuse it? Set `MAX_STEPS = 3`: what happens?
4. Run it twice and compare the two outputs. How different are they? (10 min)

### Part B: build, harden and test two tools (45 min)

Work in `Phase-wise Demos/Phase-6-AI-Agents`.

1. **Read the contract** (5 min): open `tool_dev/qa_tools.py`. Find the input models, the two descriptions and `run_tool()`. Which checklist rules can you point to in the code?
2. **Run the tool tests** (5 min): `pytest tests/test_tool_dev.py -o addopts=`. All 33 pass. Read the test names: they are the checklist.
3. **Call the tools by hand** (10 min) with the MCP Inspector from Day 43: `mcp dev tool_dev/adapters.py`. Call `search_test_results` with `limit` 500, then with `suite` "payments", then `create_bug_draft` for TC-001. Read each error: could a model fix its call from that message alone?
4. **Break a rule and let the tests catch it** (10 min): in `create_bug_draft`, delete the `if` block that refuses passed and skipped tests, and run the tests: which fail? Undo it. Then change `MAX_ERROR_CHARS` to 5000 and run them again. Undo it.
5. **Watch Claude use them** (10 min): `python -m tool_dev.demo_agent "Which checkout tests failed? Draft a bug for the most serious one."` Approve or decline when asked. Then `python -m tool_dev.eval_tool_selection` and note the accuracy.
6. **Make a description worse** (5 min): change the `search_test_results` description to just "Searches results." Run the tests first: the description lint fails. Then run the eval again: did accuracy drop? Put it back.

No Claude access? Steps 1-4 and the test half of step 6 run fully offline.

## 7. Assignment (due before Day 43)

1. Add a tool `get_page_errors` that returns browser console errors (hint: `page.on("console", ...)` collecting messages of type "error").
2. Make the agent save its final test cases to a Markdown file, and log every tool call with its input and a short result to `agent_log.txt`.
3. Write one page: where would an exploring agent help your team, and what guardrails would you require before using it on a real application?
4. **Tool development:** add a third tool, `get_flaky_history(test_id)`, that returns how often a test failed in the last 10 runs (invent the data). Give it an input model, a description, tests in the same layers as `test_tool_dev.py`, and two new cases in `eval_tool_selection.py`. Check it appears in all four adapters without writing its schema anywhere else.

## 8. Quiz

<details><summary>1. What are the three steps of the agent loop?</summary>

Decide (plan), act (call a tool), observe (read the result); repeat until done.

</details>

<details><summary>2. Why does the tool description matter?</summary>

The model reads it to decide when and how to use the tool; a vague description leads to wrong or missing tool use.

</details>

<details><summary>3. Name three stop conditions.</summary>

A final answer without a tool call, a maximum number of steps, and a limit on errors, time or cost.

</details>

<details><summary>4. Why return tool errors as text instead of crashing?</summary>

The model can read the error and try another approach, such as a different locator.

</details>

<details><summary>5. What is the agent's short-term memory here?</summary>

The message history, which holds every tool call and result so far.

</details>

<details><summary>6. When should you not build an agent?</summary>

When a fixed workflow or a single LLM call can do the job; agents add cost, time and unpredictability.

</details>

<details><summary>7. Why does create_bug_draft have both a confirm flag and a check in the host code?</summary>

The model sets the flag, so it can be wrong or be manipulated by injected text. The host program asks the human before any confirmed, state-changing call runs; the flag only decides between preview and action.

</details>

<details><summary>8. Name four things a tool test suite checks that need no model at all.</summary>

Any four of: invalid inputs rejected with the field named; filters and limits behave; previews change nothing; repeated actions are idempotent; wrong targets refused; a crashing dependency returns an error result; output stays capped and valid; every adapter exposes the same contract; descriptions meet the lint rules.

</details>

## 9. Interview questions with model answers

<details><summary>1. What is an AI agent?</summary>

An LLM running in a loop with tools: it decides an action, calls a tool, observes the result and repeats until it completes the task or hits a stop condition. It has instructions, tools, memory, stop conditions and guardrails.

</details>

<details><summary>2. How is agentic testing different from scripted automation?</summary>

Scripted tests follow fixed steps and are fast, cheap and repeatable, ideal for regression. Agents choose steps at run time, which suits exploration and plain-English tests, but they vary between runs, cost more and can make wrong decisions, so they need guardrails and validation.

</details>

<details><summary>3. What guardrails would you put on a testing agent?</summary>

Allowed sites and environments only, read-only tools by default, approval before destructive actions, step, time and cost limits, logging of every action, and checks that its findings are grounded in what it observed.

</details>

<details><summary>4. How do you design and test a tool for an AI agent?</summary>

I write one contract, a typed input model with enums, limits and descriptions, and generate every platform's schema from it so Claude, MCP, Bedrock and LangChain cannot drift. The tool validates input and returns field-level errors instead of raising, bounds its output with limits and truncation, and gives hints when nothing matches. Actions that change data preview first, need approval in the host code and are idempotent. Then I test it in layers: contract, behaviour, safety, robustness, cross-adapter contract and a description lint, all offline, plus a tool-selection eval with the real model that I re-run whenever a description changes.

</details>

## 10. Recap

1. An agent is an LLM in a decide-act-observe loop with tools.
2. Tools need clear names, descriptions and schemas; your code runs them.
3. Always set stop conditions and guardrails.
4. Agents explore; scripted tests regress. Use both.
5. Verify every agent finding: it can invent things too.
6. Build tools like APIs with a guessing client: one contract, validated inputs, bounded outputs, safe actions, layered tests and a tool-selection eval.
