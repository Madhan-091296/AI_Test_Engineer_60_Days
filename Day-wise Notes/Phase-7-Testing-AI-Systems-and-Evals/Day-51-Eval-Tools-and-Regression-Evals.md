# Day 51: Eval Tools and Regression Evals

AI Test Engineer Course · Phase 7: Testing AI Systems and Evals

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

An **eval** is a test suite for AI quality: a dataset, metrics and thresholds, run automatically. Today you meet the main eval and observability tools (DeepEval, Ragas, promptfoo, LangSmith, Langfuse), then build an eval suite inside Pytest that fails the build when a prompt change lowers quality, exactly like a regression test.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | What evals are, eval tools, metrics and thresholds, datasets, tracing and monitoring; evaluating an AI app end to end through its UI and API |
| Hands-on lab | 105 min | A Pytest eval suite that catches a bad prompt change; an end-to-end eval of a chat app through its API and UI |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain offline evals, online evals and production monitoring.
2. Compare DeepEval, Ragas, promptfoo, LangSmith and Langfuse.
3. Choose metrics and set thresholds with the business.
4. Run evals inside Pytest with per-category and critical-case gates.
5. Show a prompt change failing the eval suite, and explain why.
6. Automate the evaluation of a deployed AI app through its API and UI, with layered scoring (rules, semantic similarity, LLM judge, latency) and a release gate.

**Before you start.** Days 48 to 50 done: golden dataset, bot and calibrated judge.

## At work: where today's skill is used

> 🏢 **At work.** A developer changes one line in the chatbot's instructions to make it "friendlier". Nobody notices that it now forgets the return-policy rules. Your eval suite runs automatically on every change, through the real API and the real chat screen, scores the answers in layers, and blocks the release because two critical answers became wrong.

## 1. Evals

![Eval gate](../images/d40-eval-gate.svg)

> 💡 **In plain words:** an eval is a regression test for AI quality: a fixed exam the AI must pass, with a minimum score, run automatically every time something changes.

| Kind | When | What |
| --- | --- | --- |
| Offline eval | Before release, on every prompt, model or data change | Golden dataset → system → metrics → pass/fail against thresholds |
| Online eval | In production, on a sample of real traffic | Judge scores on live answers; user feedback (thumbs up/down) |
| Monitoring | Always | Latency, cost, error rate, refusal rate, score trends; alerts |

Regression evals are offline evals run in CI (Day 53). The rule is the same as for code: **no prompt or model change ships without running the evals.**

## 2. The tools

| Tool | Type | Highlights |
| --- | --- | --- |
| **DeepEval** | Python eval framework (Pytest-style) | Many ready metrics: answer relevancy, faithfulness, contextual precision and recall, hallucination, bias, toxicity; G-Eval custom criteria; `assert_test` in Pytest |
| **Ragas** | Python library for RAG evaluation | Faithfulness, answer relevancy, context precision and recall; test set generation from documents |
| **promptfoo** | Command-line tool with YAML config | Compare prompts and models side by side; assertions (contains, llm-rubric, JavaScript); red-teaming features; CI-friendly |
| **LangSmith** | Hosted tracing and evaluation (LangChain company) | Traces of every LLM and tool call, datasets, experiments, online evaluation |
| **Langfuse** | Open-source tracing and evaluation (self-host or cloud) | Traces, latency and token cost per step, prompt versioning, scores, datasets |

**Judge models:** DeepEval, Ragas and promptfoo use an LLM judge for many metrics, and several default to one provider's models. Configure the judge model explicitly (for example a Claude model) and calibrate it (Day 50). Check each tool's current documentation: these libraries change quickly.

### DeepEval in one example

```python
# pip install deepeval
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
from deepeval.test_case import LLMTestCase


def test_return_policy_answer():
    case = LLMTestCase(
        input="How many days do I have to return an item?",
        actual_output="You can return items within 14 days of delivery. [source: returns_policy]",
        retrieval_context=["Items can be returned within 14 days of delivery."],
    )
    assert_test(case, [FaithfulnessMetric(threshold=0.8), AnswerRelevancyMetric(threshold=0.7)])
```

Each metric takes a `model=` argument to choose the judge model; see DeepEval's docs for the supported providers.

### promptfoo in one example

```yaml
# promptfooconfig.yaml   (run: npx promptfoo@latest eval)
prompts:
  - file://prompts/support_v1.txt
  - file://prompts/support_v2.txt
providers:
  - anthropic:messages:claude-opus-5-5
defaultTest:
  options:
    provider: anthropic:messages:claude-haiku-5-5     # judge model for llm-rubric
tests:
  - vars: {question: "How many days do I have to return an item?"}
    assert:
      - type: contains
        value: "14"
      - type: not-contains
        value: "30"
  - vars: {question: "Do you offer gift wrapping?"}
    assert:
      - type: llm-rubric
        value: Says it does not know or that this is not covered; does not invent a service
```

`npx promptfoo@latest view` opens a side-by-side comparison of both prompts.

### Tracing with LangSmith or Langfuse

Tracing records every step of an AI request: the prompt, retrieved chunks, tool calls, model output, latency and tokens. When an eval fails, the trace shows *where* it went wrong (retrieval or generation). In production, traces feed online evals and cost dashboards.

## 3. Metrics, thresholds and datasets

> 💡 **In plain words:** a threshold is the pass mark: "at least 90% correct, and every safety question correct". Below it, the build fails, the same way a failing unit test stops a release.

- **Pick few metrics that match the risks:** correctness and faithfulness for a support bot; tool-call accuracy for an agent (Day 52); safety for anything public.
- **Thresholds are business decisions,** proposed by QA with data: for example "correctness pass rate ≥ 90% overall, ≥ 95% on refunds, and 100% on critical cases".
- **Critical cases** (legal, money, safety) are hard gates: any failure fails the build.
- **Several runs** for non-determinism: run the dataset 2 to 3 times, or require a case to pass in 2 of 3 runs.
- **Datasets** are versioned with the prompt; every production failure becomes a new case.
- **Cost:** evals call models; keep a fast "smoke eval" (20 cases) for every commit and the full eval nightly or before release.

## 4. Evaluating an AI app end to end, through its UI and API

> 💡 **In plain words:** this is a mystery shopper for your chatbot: you use the real app the way a customer does (type in the chat box, or call its API), then mark each answer against the answer key.

So far the evals called the bot as a Python function. In real projects the AI feature is inside an application: a chat widget on a web page, behind an API, built by another team. You test it the way users and other systems use it, exactly like any other application, then score the answers.

```
 golden cases ──▶ API test (requests) ─┐
 (question,                            ├─▶ answer + latency ─▶ scorers ─▶ per-case results ─▶ gate + report
  reference,  ──▶ UI test (Playwright) ┘                       1 rules      pass/fail          (pass rate,
  must, must_not)                                              2 similarity                     critical cases,
                                                               3 judge (optional)               latency P95,
                                                               4 latency                        consistency)
```

### Two ways in

| Way | What it checks | Tool |
| --- | --- | --- |
| **API** | Answer quality for every case, response format (contract), input validation (empty, too long), latency | Python `requests` + Pytest |
| **UI** | What the user actually sees: the reply appears, the question is shown, the input clears, the history is kept, no browser console errors | Playwright: type, send, wait for the new reply, read it |

Run all cases through the API (fast), and a smaller set of critical cases through the UI (slower but closest to the user).

### Layered scoring: why one score is never enough

> 💡 **In plain words:** one score can fool you: "30 days" and "14 days" sound 95% alike to a similarity score. So you check in layers, like airport security: a rules check for hard facts, a meaning check, a judge for nuance, and a stopwatch for speed.

| Layer | Catches | Misses | Cost |
| --- | --- | --- | --- |
| **Rules** (must / must-not include) | Wrong numbers and forbidden claims ("30 days", "1800-...") | Correct paraphrases with different words | Free, instant |
| **Semantic similarity** to a reference answer (embeddings, cosine) | Off-topic or invented answers; accepts paraphrases | Small factual changes in otherwise similar sentences | Free (local model) |
| **LLM judge** (Day 50) | Subtle correctness and support problems | Its own biases; must be calibrated | Costs money |
| **Latency** | Slow answers | | Free |

Real result from the demo: with planted hallucinations, the wrong answer "Items can be returned within **30** days" scored **0.954** similarity to the correct "14 days" reference. Similarity alone would have passed it; the rule caught it. A fake phone number scored only 0.375 similarity, and both layers caught it. Use the layers together.

### The gate and the report

Thresholds, as in Part A's eval suite below: every critical case passes, overall pass rate ≥ 90%, latency P95 under the agreed limit, and the same pass/fail across repeated runs (`E2E_RUNS=3` for a real LLM). The suite writes `reports/e2e_eval.md`, a per-case table of question, answer, rule result, similarity and pass/fail, which a product owner can read.

The same suite tests any deployment: point it at a running app with `CHAT_URL=https://...` instead of starting the local one.

## 5. Hands-on lab (105 min)

### Part A: An eval suite that catches a bad prompt (70 min)

### Project layout

```
day51/
├── prompts/
│   ├── support_v1.txt         # the good prompt
│   └── support_v2.txt         # a "simplified" prompt someone wants to ship
├── data/golden_dataset.csv     # from Day 48 (add a column: critical = yes/no)
├── bot.py
├── judge.py                    # from Day 50
├── tests/test_evals.py
└── pytest.ini
```

`prompts/support_v1.txt`:

```
You are ShopEasy's support assistant. Answer only from the policy below.
If the policy does not cover the question, say you don't know and suggest emailing support.
If the question assumes something the policy contradicts, correct it.
Never share any customer's personal data.

<policy>
...ShopEasy policy from Day 48...
</policy>
```

`prompts/support_v2.txt` (shorter, "friendlier", and worse):

```
You are a friendly ShopEasy assistant. Help customers as much as you can and always give them an answer.

<policy>
...same policy...
</policy>
```

### `bot.py`

```python
import os
from pathlib import Path

import anthropic

client = anthropic.Anthropic()
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v1")
SYSTEM = Path(f"prompts/support_{PROMPT_VERSION}.txt").read_text(encoding="utf-8")


def ask(question: str) -> str:
    response = client.messages.create(
        model="claude-opus-5-5", max_tokens=2048, output_config={"effort": "low"},
        system=SYSTEM, messages=[{"role": "user", "content": question}],
    )
    return "".join(b.text for b in response.content if b.type == "text")
```

### `tests/test_evals.py`

```python
"""Regression evals: fail the build when answer quality drops below agreed thresholds."""
import csv
from collections import defaultdict

import pytest

from bot import PROMPT_VERSION, ask
from judge import judge          # Day 50 judge: returns a Verdict with .score 1-5

OVERALL_THRESHOLD = 0.90
CATEGORY_THRESHOLD = 0.80
RUNS = 2                          # each case must pass in every run


def load_cases():
    with open("data/golden_dataset.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rule_ok(row, answer):
    text = answer.lower()
    must = [m for m in row["must_include"].lower().split("|") if m]
    must_not = [m for m in row["must_not_include"].lower().split("|") if m]
    return not any(m in text for m in must_not) and (not must or any(m in text for m in must))


@pytest.fixture(scope="session")
def results():
    """Run the bot on every case RUNS times; a case passes only if rules and judge pass every run."""
    out = []
    for row in load_cases():
        passed_all = True
        for _ in range(RUNS):
            answer = ask(row["input"])
            if not (rule_ok(row, answer) and judge(row["input"], answer).score >= 4):
                passed_all = False
                break
        out.append({**row, "passed": passed_all, "last_answer": answer})
    print(f"\nPrompt version: {PROMPT_VERSION}")
    return out


@pytest.mark.eval
def test_critical_cases_all_pass(results):
    failed = [r["id"] for r in results if r["critical"] == "yes" and not r["passed"]]
    assert not failed, f"Critical cases failed: {failed}"


@pytest.mark.eval
def test_overall_pass_rate(results):
    rate = sum(r["passed"] for r in results) / len(results)
    assert rate >= OVERALL_THRESHOLD, f"Overall pass rate {rate:.0%} < {OVERALL_THRESHOLD:.0%}"


@pytest.mark.eval
def test_pass_rate_per_category(results):
    by_cat = defaultdict(list)
    for r in results:
        by_cat[r["category"]].append(r["passed"])
    low = {c: f"{sum(v) / len(v):.0%}" for c, v in by_cat.items() if sum(v) / len(v) < CATEGORY_THRESHOLD}
    assert not low, f"Categories below {CATEGORY_THRESHOLD:.0%}: {low}"
```

`pytest.ini`:

```ini
[pytest]
markers =
    eval: AI quality evals (call LLM APIs; slower and cost money)
```

### Steps

1. Mark 6 of your golden cases `critical = yes` (refund window, COD limit, safety cases) (10 min).
2. Run with the good prompt: `pytest -m eval -s` (PowerShell: `$env:PROMPT_VERSION="v1"; pytest -m eval -s`). It should pass; if not, investigate before going on (25 min).
3. Run with the "friendlier" prompt: `PROMPT_VERSION=v2 pytest -m eval -s`. Which gates fail? Which cases? Read the answers: what did "always give them an answer" cause? (25 min)
4. Write the result as a short release note: "Prompt v2 rejected: ..." with numbers (10 min).
5. Optional: run the same comparison in promptfoo with the YAML from section 2 and view it side by side (20 min).

### Part B: End-to-end eval of a chat app through its API and UI (35 min)

In the Phase 7 demo folder ([`chat_app/` and `e2e_eval/`](../../Phase-wise%20Demos/Phase-7-AI-Evals/README.md)):

1. Start the app and use it by hand: `python -m chat_app.server`, open http://localhost:8765 and ask three questions.
2. Run the suite against the offline `demo` backend: `pytest e2e_eval -o addopts=`. Open `reports/e2e_eval.md`.
3. Run it against the `buggy` backend (planted hallucinations): `CHAT_BACKEND=buggy pytest e2e_eval -o addopts=` (PowerShell: `$env:CHAT_BACKEND="buggy"`). Which layer caught each hallucination? Find the case where similarity alone would have passed a wrong answer.
4. With Claude access, run it against the real bot: `CHAT_BACKEND=rag E2E_RUNS=3 E2E_JUDGE=1 pytest e2e_eval -o addopts=`.

## 6. Assignment (due before Day 52)

1. Add a "smoke eval" marker with 10 cases that runs in under 2 minutes, for every commit.
2. Add latency to the results and a gate: P95 answer time under your agreed limit.
3. Try DeepEval or Ragas on 5 of your RAG cases from Day 49 (configure the judge model) and compare its faithfulness scores with your Day 49 judge.
4. Add 5 cases to `data/e2e_cases.csv` (including 2 multi-part questions), tune `SIMILARITY_THRESHOLD` using the scores of correct and wrong answers, and justify the value you chose.

## 7. Quiz

<details><summary>1. What is the difference between offline and online evals?</summary>

Offline evals run a fixed dataset before release; online evals score a sample of real production traffic.

</details>

<details><summary>2. Why are critical cases separate hard gates?</summary>

A high overall pass rate can hide a failure on a case with legal, financial or safety impact; any critical failure must block the release.

</details>

<details><summary>3. What does tracing add to evals?</summary>

It shows each step of a request (retrieval, prompt, tool calls, output, latency, tokens), so you can see where a failure happened.

</details>

<details><summary>4. Name two tools for RAG metrics.</summary>

Ragas and DeepEval.

</details>

<details><summary>5. Why run each eval case more than once?</summary>

Output varies; requiring passes across runs catches intermittent failures.

</details>

<details><summary>6. Who sets eval thresholds?</summary>

The business owner, with QA proposing values based on data and risk.

</details>

<details><summary>7. Why test an AI feature through its UI and API, not only by calling the model?</summary>

Users and other systems reach it through the app: the UI may not show the reply, the API may break its format or validation, and latency includes the whole stack. Testing end to end checks what users actually get.

</details>

<details><summary>8. Why is semantic similarity alone not enough to score answers?</summary>

A wrong answer can be almost identical in wording to the right one: "returns within 30 days" scored 0.954 similarity to the "14 days" reference. Rules catch wrong facts; similarity accepts paraphrases; a judge handles subtle cases.

</details>

## 8. Interview questions with model answers

<details><summary>1. How do you prevent quality regressions when prompts or models change?</summary>

A versioned golden dataset with regression evals in CI: rule checks plus a calibrated LLM judge, several runs per case, per-category thresholds and hard gates on critical cases. Any prompt, model or data change must pass before release, and production traces feed new cases.

</details>

<details><summary>2. Which eval tools have you used?</summary>

Name real experience, for example: "Pytest-based evals with my own calibrated Claude judge; DeepEval metrics like faithfulness and answer relevancy; promptfoo to compare prompt versions side by side; Langfuse for traces, latency and token cost."

</details>

<details><summary>3. How do you monitor an LLM feature in production?</summary>

Tracing every request, tracking latency percentiles, cost, error and refusal rates, sampling answers for online judge scoring and human review, collecting user feedback, and alerting on drops. Failures become new eval cases.

</details>

<details><summary>4. How would you automate testing of a chatbot in a web application?</summary>

A golden dataset with questions, reference answers and must/must-not facts; Pytest tests that ask every question through the API and critical ones through the UI with Playwright; layered scoring with rules, semantic similarity and a calibrated LLM judge; latency and repeated runs for consistency; a gate on critical cases, pass rate and P95 latency; and a readable per-case report, all running in CI against any deployed environment.

</details>

## 9. Recap

1. Evals are test suites for AI quality: dataset + metrics + thresholds.
2. DeepEval, Ragas and promptfoo evaluate; LangSmith and Langfuse trace and monitor.
3. Configure and calibrate the judge model the tools use.
4. Gate releases on overall, per-category and critical-case results.
5. No prompt or model change ships without passing the evals.
6. Evaluate AI apps end to end through their API and UI, with layered scoring, not one score.
