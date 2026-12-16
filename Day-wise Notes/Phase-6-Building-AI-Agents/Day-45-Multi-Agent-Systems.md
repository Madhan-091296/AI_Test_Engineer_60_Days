# Day 45: Multi-Agent Systems and Agent Frameworks

AI Test Engineer Course · Phase 6: Building AI Agents

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

One agent doing everything gets confused and expensive. Splitting work between specialised agents (a planner, an executor, a reporter) makes each part simpler and easier to test. Today you learn multi-agent patterns, the main frameworks (LangGraph, CrewAI, Google ADK), and the controls a real pipeline needs: human approval, guardrails, and cost and latency limits. You build a three-step pipeline that plans, runs and reports a regression pack.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Why multi-agent, common patterns, frameworks overview, human-in-the-loop, guardrails, cost and latency |
| Hands-on lab | 90 min | Planner → human approval → executor → reporter pipeline for your test suite |
| Recap and assignment | 15 min | Quiz review, assignment brief (the Phase 6 review is on Day 47) |

**Learning objectives.** After today you can:

1. Explain when to split work across several agents, and when not to.
2. Describe the planner-executor-reporter and supervisor patterns.
3. Compare LangGraph, CrewAI and Google ADK at a high level.
4. Add a human approval step and guardrails to an AI pipeline.
5. Measure and control cost and latency.

**Before you start.** Days 41 to 44 done. Your Day 32 framework.

## At work: where today's skill is used

> 🏢 **At work.** A release pipeline uses three AI helpers: one reads the code change and decides which areas are risky, one picks the tests to run, one writes the summary for the release manager. A human approves before anything is run on the shared environment. This is a multi-agent system, and your job is to make it reliable and to test it.

## 1. Why multi-agent?

> 💡 **In plain words:** one person doing everything in a restaurant is slow and makes mistakes; a kitchen with a chef, a waiter and a cashier, each with a clear job, works better. Multi-agent systems split an AI job the same way.

| Single agent | Multi-agent |
| --- | --- |
| One long prompt with every rule | Each agent has a short, focused prompt |
| All tools available at every step: more wrong choices | Each agent gets only the tools it needs |
| Context grows with every step | Each agent sees only what it needs |
| Hard to test which part failed | Each agent can be tested on its own |

But: more agents means more calls, more latency and more cost. **Rule:** start with one call, then a workflow, then one agent; split into several only when a single agent clearly struggles.

## 2. Common patterns

![Multi-agent patterns](../images/d36-patterns.svg)

| Pattern | Shape | Testing example |
| --- | --- | --- |
| Pipeline (sequential) | A → B → C | Planner selects tests → executor runs them → reporter writes the summary |
| Supervisor / orchestrator | One lead agent hands sub-tasks to workers | Lead splits "test the release" into UI, API and accessibility workers |
| Parallel fan-out | Several agents at once, results merged | Three agents explore three features at the same time |
| Reviewer / critic | One agent produces, another checks | Generator writes test cases, reviewer checks them against requirements |
| Human-in-the-loop | A person approves at key points | Tester approves the selected tests before they run |

**Not everything needs to be an agent.** In a testing pipeline, the executor should usually be plain code that runs Pytest: deterministic, fast and free. Use LLMs where judgement is needed (selecting tests from a change description, summarising failures).

## 3. Frameworks overview

| Framework | Idea | Good for |
| --- | --- | --- |
| **LangGraph** (LangChain) | Workflows as a graph: nodes (steps or agents) and edges (what runs next), with shared state, loops and checkpoints | Precise control, human approval interrupts, complex flows |
| **CrewAI** | A "crew" of role-based agents (role, goal, backstory) with tasks | Quick role-based prototypes |
| **Google ADK** (Agent Development Kit) | Code-first agents with workflow agents (sequential, parallel, loop) and tools; strong Gemini and Google Cloud integration | Google Cloud projects |
| **Provider SDKs** (Anthropic, OpenAI Agents SDK) | Tool calling and agent loops from the model provider; Anthropic also offers hosted managed agents | Simple to medium agents without extra framework layers |

Frameworks change fast. Learn the concepts (state, nodes, tools, handoffs, approvals); the syntax you can look up. Plain Python, as in today's lab, is often enough.

**Go deeper:** [Day 46: LangChain and LangGraph](Day-46-LangChain-and-LangGraph.md) builds these ideas hands-on, and [Day 47: Amazon Bedrock and Bedrock Agents](Day-47-Amazon-Bedrock-and-Bedrock-Agents.md) covers managed agents on AWS.

## 4. Human-in-the-loop, guardrails, cost and latency

> 💡 **In plain words:** human-in-the-loop is a bank's "second signature" rule: the system can prepare the payment, but a person must approve before money moves.

**Human approval** before: running against shared environments, creating or closing Jira tickets, anything costly or irreversible.

**Guardrails:**

- Input guardrails: validate what goes into each agent (allowed test names only, no secrets).
- Output guardrails: validate what comes out (schema-valid JSON, test names that exist, no invented results).
- Tool guardrails: least privilege; allowed environments only.
- Budget guardrails: maximum tokens, calls and time per run.

**Cost and latency control:**

- Use a smaller or faster model for simple agents (summaries), a stronger one for hard reasoning.
- Give each agent only the context it needs.
- Run independent agents in parallel.
- Cache results that do not change (the test list).
- Log tokens and time per agent; set alerts.

## 5. Hands-on lab: plan, approve, run, report (90 min)

![Multi-agent pipeline](../images/d36-pipeline.svg)

The pipeline:

```
Change description → [Planner LLM] selects tests → [Human approval] → [Executor: pytest] → [Reporter LLM] → release summary
```

Put this file in the root of your Day 32 framework.

```python
# regression_pipeline.py
"""Day 45 lab: planner -> human approval -> executor -> reporter."""
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import anthropic
from pydantic import BaseModel

client = anthropic.Anthropic()
MODEL = "claude-opus-5-5"
usage_log = []          # (agent, tokens, seconds) for cost and latency tracking


class SelectedTest(BaseModel):
    test_id: str
    reason: str                 # the reason travels WITH its test, so they can never get out of step


class TestPlan(BaseModel):
    selected: list[SelectedTest]
    risk_notes: str

    @property
    def test_ids(self) -> list[str]:
        return [s.test_id for s in self.selected]


def collect_tests() -> list[str]:
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"],
                         capture_output=True, text=True, timeout=120).stdout
    return [line.strip() for line in out.splitlines() if "::" in line]


def planner(change: str, all_tests: list[str]) -> TestPlan:
    started = time.time()
    response = client.messages.parse(
        model=MODEL, max_tokens=8000,
        system="You are a test planning agent. Select the tests most likely to catch regressions "
               "from the described change. Choose ONLY from the given test ids, copied exactly. "
               "Always include tests marked as smoke-critical flows (login, checkout).",
        messages=[{"role": "user", "content":
                   f"Change: {change}\n\nAvailable tests:\n" + "\n".join(all_tests)}],
        output_format=TestPlan,
    )
    usage_log.append(("planner", response.usage.input_tokens + response.usage.output_tokens,
                      round(time.time() - started, 1)))
    plan = response.parsed_output
    # output guardrail: drop anything that is not a real test id (with its reason)
    plan.selected = [s for s in plan.selected if s.test_id in all_tests]
    return plan


def human_approval(plan: TestPlan) -> bool:
    print("\nPlanned tests:")
    for s in plan.selected:
        print(f"  - {s.test_id}\n      why: {s.reason}")
    print(f"Risk notes: {plan.risk_notes}")
    return input("\nRun these tests? (y/n): ").strip().lower() == "y"


def executor(tests: list[str]) -> str:
    """Deterministic: runs pytest. No LLM needed here."""
    subprocess.run([sys.executable, "-m", "pytest", *tests, "-q",
                    "--junitxml=reports/pipeline_junit.xml"], timeout=1800)
    return "reports/pipeline_junit.xml"


def summarise_junit(path: str) -> str:
    root = ET.parse(path).getroot()
    lines = []
    for case in root.iter("testcase"):
        failure = case.find("failure")
        error = case.find("error")
        status = "FAILED" if failure is not None else "ERROR" if error is not None else "passed"
        detail = (failure if failure is not None else error)
        message = detail.get("message", "")[:300] if detail is not None else ""
        lines.append(f"{case.get('classname')}::{case.get('name')} {status} {message}")
    return "\n".join(lines)


def reporter(change: str, results: str) -> str:
    started = time.time()
    response = client.messages.create(
        model=MODEL, max_tokens=4000,
        system="You are a QA reporting agent. Write a short release test summary for a product owner: "
               "counts, each failure with its likely impact, and a go / no-go recommendation. "
               "Use only the results given; do not invent tests or causes.",
        messages=[{"role": "user", "content": f"Change: {change}\n\nResults:\n{results}"}],
    )
    usage_log.append(("reporter", response.usage.input_tokens + response.usage.output_tokens,
                      round(time.time() - started, 1)))
    return "".join(b.text for b in response.content if b.type == "text")


if __name__ == "__main__":
    change = input("Describe the change in this release: ")
    plan = planner(change, collect_tests())
    if not plan.selected:
        sys.exit("Planner selected no valid tests.")
    if not human_approval(plan):
        sys.exit("Stopped by the tester.")
    junit = executor(plan.test_ids)
    print("\n" + reporter(change, summarise_junit(junit)))
    print("\nUsage:", usage_log)
```

Notice the shape of `TestPlan`: each selected test carries its own reason. An earlier version had two parallel lists (`selected_tests` and `reasons`); when the guardrail removed an invented test id, the reasons shifted by one and the approval screen showed each test with **another test's** reason, at exactly the moment a human relies on it. Structure the output so that related values cannot drift apart.

### Steps

1. Run it with the change "The checkout page now validates postal codes and the cart badge was redesigned." Review the planner's choices: are they sensible? Did it include login and checkout? (25 min)
2. Reject the plan once (answer `n`) and confirm nothing runs (5 min).
3. Break one checkout test on purpose, run again, and read the report. Does the reporter describe the failure accurately, or add causes it could not know? (25 min)
4. Guardrail test: change the planner prompt to encourage inventing test names ("you may suggest new tests"). Does the output guardrail remove them? (15 min)
5. Record tokens and seconds per agent. Which agent costs the most? How could you reduce it? (20 min)

### Optional: the same pipeline in LangGraph

```python
# pip install langgraph
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class PipelineState(TypedDict, total=False):
    change: str
    plan: TestPlan
    junit: str
    report: str


graph = StateGraph(PipelineState)
graph.add_node("plan", lambda s: {"plan": planner(s["change"], collect_tests())})
graph.add_node("run", lambda s: {"junit": executor(s["plan"].test_ids)})
graph.add_node("report", lambda s: {"report": reporter(s["change"], summarise_junit(s["junit"]))})
graph.add_edge(START, "plan")
graph.add_edge("plan", "run")
graph.add_edge("run", "report")
graph.add_edge("report", END)

pipeline = graph.compile()
result = pipeline.invoke({"change": "Postal code validation added"})
print(result["report"])
```

LangGraph adds checkpoints and built-in interrupts for human approval between nodes; see its documentation for the current API.

## 6. Assignment (due before Day 46)

1. **Cost and latency budget.** From your usage log, write a small table: tokens and seconds per agent for three different change descriptions. Set a budget (for example "under 20,000 tokens and 60 seconds per run") and add a check that stops the pipeline with a clear message when the planner's plan would exceed it.
2. **A second guardrail.** Make the executor refuse any test id that is not in `collect_tests()`, even if the planner and the human both approved it. Prove it with a test that passes an invented test id.
3. **Failure modes.** List five ways this pipeline can fail (for example the planner selects nothing, pytest crashes, the reporter invents a cause). For each, write what the pipeline does today and what it should do. Fix the two most likely ones.
4. **Write-up (half a page).** When is a multi-agent pipeline worth its extra cost and complexity compared with one agent or a plain script? Use your numbers from task 1.

## 7. Coming next

Day 46 rebuilds these ideas with LangChain and LangGraph, and Day 47 with Amazon Bedrock and Bedrock Agents. The Phase 6 review is at the end of Day 47.

## 8. Quiz

<details><summary>1. When should you split one agent into several?</summary>

When a single agent struggles with too many tools, rules or context, and the work divides naturally into roles that can be tested separately.

</details>

<details><summary>2. Why is the executor plain code instead of an LLM agent?</summary>

Running tests needs no judgement; plain code is deterministic, fast and free.

</details>

<details><summary>3. What does the output guardrail in the planner do?</summary>

Removes any test id that is not in the real list, so invented tests are never run.

</details>

<details><summary>4. Name three ways to reduce multi-agent cost.</summary>

Any three of: smaller models for simple agents, less context per agent, caching, deterministic code where possible, fewer agents, parallel runs for latency.

</details>

<details><summary>5. What is a supervisor pattern?</summary>

A lead agent breaks a task into sub-tasks, delegates them to worker agents, and combines their results.

</details>

## 9. Interview questions with model answers

<details><summary>1. Have you built multi-agent systems for testing?</summary>

Yes: a pipeline where a planner LLM selects regression tests from a change description using only real test ids, a tester approves the plan, plain code runs Pytest, and a reporter LLM writes a go/no-go summary from the JUnit results. I tracked tokens and time per agent and added input, output and budget guardrails.

</details>

<details><summary>2. Compare LangGraph and CrewAI.</summary>

LangGraph models workflows as graphs with explicit state, edges, loops, checkpoints and human interrupts, giving precise control. CrewAI defines role-based agents and tasks, which is quicker for prototypes but less precise. The choice depends on how much control and auditability the workflow needs.

</details>

<details><summary>3. How do you keep AI pipelines safe and affordable?</summary>

Human approval for impactful steps, least-privilege tools, schema validation of outputs, allowed-list checks, budgets on tokens and time, logging of every agent's input, output and cost, and deterministic code wherever judgement is not needed.

</details>

## 10. Recap

1. Split work across agents only when one agent clearly struggles.
2. Pipeline, supervisor, fan-out, reviewer and human-in-the-loop are the common patterns.
3. Keep execution deterministic: plain code runs tests; LLMs plan and report.
4. Human approval, input and output guardrails, and budgets keep pipelines safe.
5. Measure tokens and time per agent to control cost and latency.
