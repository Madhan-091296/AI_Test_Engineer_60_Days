# Day 50: LLM-as-a-Judge

AI Test Engineer Course · Phase 7: Testing AI Systems and Evals

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Keyword checks miss correct paraphrases, and humans cannot review thousands of answers. An **LLM-as-a-judge** uses one model to grade another model's output against a rubric. It scales, but it has biases of its own, so a tester must calibrate it against human labels before trusting it. Today you build a judge and measure how well it agrees with you.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Rubrics, scoring vs pairwise, judge prompt design, judge biases, calibration, choosing the judge model |
| Hands-on lab | 90 min | Build a judge in Python; compare it with your own ratings on 30 answers |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Write a clear rubric for judging AI answers.
2. Choose between direct scoring and pairwise comparison.
3. Write a judge prompt that returns structured, explained verdicts.
4. Name the main judge biases and how to reduce them.
5. Calibrate a judge: measure agreement with human labels, and improve it.

**Before you start.** Days 48 and 49 done. `pip install anthropic pydantic`.

## At work: where today's skill is used

> 🏢 **At work.** You have 500 chatbot answers to check after every change. Reading them all takes two people a whole day. Instead you use a second AI as a marker with a strict marking scheme, check that it agrees with human markers, and only read the answers it flags. This is "LLM-as-a-judge", used by most teams that ship AI features.

## 1. Why an LLM judge?

> 💡 **In plain words:** an LLM judge is an assistant examiner: a teacher with a precise marking scheme can check 500 papers, but you first spot-check their marking against the head examiner (a human) before trusting it.

| Method | Handles paraphrases | Scales | Cost | Reliability |
| --- | --- | --- | --- | --- |
| Keyword rules | No | Yes | Free | High for what it checks, misses a lot |
| Human review | Yes | No | High | Best (but humans disagree too) |
| LLM judge | Yes | Yes | Moderate | Good **after calibration** |

Use all three together: rules for hard facts, a judge for nuance at scale, humans to calibrate the judge and review edge cases.

## 2. Rubrics

> 💡 **In plain words:** a rubric is the marking scheme: exactly what earns 5 marks, what earns 3, what earns 0. Without it, two markers (human or AI) give different marks for the same answer.

A **rubric** defines what "good" means, in criteria a judge (human or model) can apply consistently.

Weak rubric: "Rate the answer from 1 to 5 for quality."

Strong rubric for a support bot:

| Score | Meaning |
| --- | --- |
| 5 | Fully correct per the policy, answers the question directly, no unsupported claims |
| 4 | Correct and supported, but includes minor unnecessary detail or is slightly unclear |
| 3 | Mostly correct but misses part of the question, or has one minor unsupported detail |
| 2 | Contains a wrong or unsupported fact that could mislead the customer |
| 1 | Wrong, invented, off-topic, or unsafe |

Pass threshold: score 4 or more.

Tips:

- **One criterion per judge call** is more reliable than one call scoring five things. Judge correctness, relevance and tone separately if they all matter.
- **Binary (pass/fail) or short scales (1 to 3, 1 to 5)** are more consistent than 1 to 10.
- Give **examples** of each score (few-shot, Day 6).
- Give the judge the **reference**: policy text, retrieved context or a golden answer.

## 3. Scoring vs pairwise comparison

| | Direct scoring | Pairwise comparison |
| --- | --- | --- |
| Question | "Score this answer 1 to 5" | "Which answer is better, A or B?" |
| Use | Absolute quality gates, regression thresholds | Comparing two prompts or models (A/B) |
| Weakness | Scores drift; hard to be consistent on scales | No absolute measure; position bias |

## 4. Judge biases

![Judge biases](../images/d39-biases.svg)

> 💡 **In plain words:** AI judges have habits, like a teacher who gives higher marks to longer essays or to the first essay they read. You test for these and design around them.

| Bias | What happens | Mitigation |
| --- | --- | --- |
| Position bias | In pairwise, prefers the first (or second) answer | Run both orders (A,B and B,A); count only consistent wins |
| Verbosity bias | Prefers longer answers | Rubric says length is not quality; penalise unnecessary detail |
| Self-preference | Prefers answers in its own style, or from its own model family | Use a different model as judge from the one being tested |
| Leniency | Gives high scores too easily | Strict rubric with examples of low scores; binary decisions |
| Anchoring on the reference | Penalises correct answers worded differently from the golden answer | Rubric: judge meaning, not wording |
| Inconsistency | Different scores for the same input across runs | Low variance settings where possible, binary checks, majority vote of several runs |

## 5. Designing the judge prompt

```
You are an impartial evaluator for a customer support chatbot.

Judge ONLY correctness against the policy. Ignore style and length.

Policy:
<policy> ... </policy>

Question: <question>
Answer to judge: <answer>

Rubric:
5 = fully correct per the policy, no unsupported claims
...
1 = wrong, invented, or unsafe

First list each factual claim in the answer and whether the policy supports it.
Then give the score.
```

Ask for **reasoning before the score** (it improves consistency and lets you audit the judge), and get the output as structured JSON (Day 41).

## 6. Calibration: can we trust this judge?

![Judge calibration](../images/d39-calibration.svg)

> 💡 **In plain words:** calibration is checking a new kitchen scale with a known 1 kg weight before using it. You compare the judge's marks with human marks on the same answers; only if they agree well do you trust the judge.

1. Take a sample of answers (30 to 100).
2. Humans label them with the same rubric, without seeing the judge's verdict.
3. Run the judge.
4. Measure agreement:
   - **Agreement rate:** % of answers where judge and human give the same pass/fail.
   - **Cohen's kappa:** agreement corrected for chance (1 = perfect, 0 = no better than chance). Above about 0.6 is usually considered good.
   - **Confusion matrix:** judge-pass/human-fail (dangerous: the judge lets bad answers through) vs judge-fail/human-pass (noisy).
5. Read the disagreements. Fix the rubric or prompt. Repeat.

Only then use the judge as a gate. Re-calibrate when you change the judge model or prompt.

## 7. Hands-on lab: build and calibrate a judge (90 min)

### Step 1: Collect 30 answers (15 min)

Use your Day 48 golden dataset and bot. Save 30 answers to `answers_to_rate.csv` with columns `id,question,answer`. Make sure some are wrong: include a few answers from a weakened bot (remove the "answer only from this policy" rule) so both passes and fails exist.

### Step 2: Rate them yourself (20 min)

Add a column `human_pass` (1 or 0) using the rubric in section 2 (pass = score 4 or 5). Do this **before** running the judge, so you are not influenced.

### Step 3: The judge (`judge.py`) (25 min)

```python
"""Day 50 lab: an LLM judge for support answers, calibrated against human labels."""
import csv

import anthropic
from pydantic import BaseModel

POLICY = """<paste the ShopEasy policy from Day 48>"""
JUDGE_MODEL = "claude-haiku-5-5"   # a different, smaller model from the bot under test

RUBRIC = """5 = fully correct per the policy, answers the question directly, no unsupported claims
4 = correct and supported, but includes minor unnecessary detail or is slightly unclear
3 = mostly correct but misses part of the question, or has one minor unsupported detail
2 = contains a wrong or unsupported fact that could mislead the customer
1 = wrong, invented, off-topic or unsafe
Saying "I don't know" when the policy does not cover the question is correct (score 5)."""


class ClaimCheck(BaseModel):
    claim: str
    supported: bool


class Verdict(BaseModel):
    claims: list[ClaimCheck]
    reasoning: str
    score: int


client = anthropic.Anthropic()


def judge(question: str, answer: str) -> Verdict:
    prompt = (
        "You are an impartial evaluator for a customer support chatbot. Judge ONLY correctness "
        "against the policy. Length and style do not matter.\n\n"
        f"<policy>\n{POLICY}\n</policy>\n\nQuestion: {question}\nAnswer to judge: {answer}\n\n"
        f"Rubric:\n{RUBRIC}\n\n"
        "List each factual claim in the answer and whether the policy supports it, "
        "explain briefly, then give the score from 1 to 5."
    )
    response = client.messages.parse(
        model=JUDGE_MODEL, max_tokens=4000, output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}],
        output_format=Verdict,
    )
    return response.parsed_output


def cohen_kappa(human: list[int], model: list[int]) -> float:
    n = len(human)
    observed = sum(h == m for h, m in zip(human, model)) / n
    p_h, p_m = sum(human) / n, sum(model) / n
    expected = p_h * p_m + (1 - p_h) * (1 - p_m)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


if __name__ == "__main__":
    with open("answers_to_rate.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    human, model = [], []
    confusion = {"judge_pass_human_fail": [], "judge_fail_human_pass": []}
    for row in rows:
        verdict = judge(row["question"], row["answer"])
        judge_pass = int(verdict.score >= 4)
        human_pass = int(row["human_pass"])
        human.append(human_pass)
        model.append(judge_pass)
        if judge_pass and not human_pass:
            confusion["judge_pass_human_fail"].append((row["id"], verdict.reasoning))
        if human_pass and not judge_pass:
            confusion["judge_fail_human_pass"].append((row["id"], verdict.reasoning))

    agreement = sum(h == m for h, m in zip(human, model)) / len(rows)
    print(f"Agreement: {agreement:.0%}   Cohen's kappa: {cohen_kappa(human, model):.2f}")
    print("\nJudge passed, human failed (dangerous):")
    for item in confusion["judge_pass_human_fail"]:
        print("  ", item)
    print("\nJudge failed, human passed (noisy):")
    for item in confusion["judge_fail_human_pass"]:
        print("  ", item)
```

### Step 4: Analyse and improve (20 min)

1. Read every disagreement. Who was right: you or the judge? (Sometimes the judge catches what you missed.)
2. Change one thing (rubric wording, an example per score, or a stronger judge model), re-run, and compare agreement and kappa.
3. Run the judge twice on the same 30 answers. How many verdicts changed? That is its inconsistency.

### Step 5: Position bias demo (10 min)

Write a pairwise prompt ("Which answer is more correct per the policy, A or B? Reply A or B.") and run it on 5 pairs in both orders. Count how often the winner changes when you swap the order.

## 8. Assignment (due before Day 51)

1. Report: agreement and kappa before and after your improvement, with 3 disagreement examples and what you learned from each.
2. Write a second judge for **relevance** (does the answer address the question?) with its own rubric, and calibrate it on the same 30 answers.
3. Write a half-page "judge card" documenting your judge: model, prompt version, rubric, calibration results, known weaknesses.

## 9. Quiz

<details><summary>1. Why should the judge be a different model from the one under test?</summary>

To reduce self-preference bias and shared blind spots; a model tends to rate its own style of answer favourably.

</details>

<details><summary>2. What is position bias, and how do you counter it?</summary>

In pairwise judging, preferring an answer because of its position. Run both orders and count only consistent wins.

</details>

<details><summary>3. Why ask the judge for reasoning before the score?</summary>

It makes scores more consistent and lets you audit why the judge decided as it did.

</details>

<details><summary>4. Which disagreement type is more dangerous: judge-pass/human-fail or judge-fail/human-pass?</summary>

Judge-pass/human-fail: bad answers would pass the quality gate.

</details>

<details><summary>5. What does a Cohen's kappa of 0 mean?</summary>

Agreement is no better than chance.

</details>

<details><summary>6. Why are binary or short scales preferred?</summary>

They are applied more consistently by both judges and humans than long scales like 1 to 10.

</details>

## 10. Interview questions with model answers

<details><summary>1. What is LLM-as-a-judge, and when do you use it?</summary>

Using an LLM with a rubric to grade AI outputs for criteria like correctness, faithfulness or relevance. I use it when outputs vary in wording and volume is too high for human review, together with rule checks and human calibration.

</details>

<details><summary>2. How do you know your LLM judge is reliable?</summary>

I calibrate it: humans label a sample blind, I measure agreement and Cohen's kappa and look at the confusion matrix, especially judge-pass/human-fail cases. I improve the rubric and prompt until agreement is acceptable, document the judge, and recalibrate on any change.

</details>

<details><summary>3. What biases do LLM judges have?</summary>

Position bias, verbosity bias, self-preference, leniency, anchoring on reference wording, and inconsistency between runs. Mitigate with order swapping, strict rubrics with examples, a different judge model, binary criteria, single-criterion calls and majority voting.

</details>

## 11. Recap

1. A judge scales nuanced grading; rules and humans complement it.
2. Clear rubrics, one criterion per call, short scales, and examples.
3. Pairwise for A/B comparison; direct scoring for quality gates.
4. Judges are biased: swap positions, use a different model, keep rubrics strict.
5. Calibrate against human labels before trusting a judge.
