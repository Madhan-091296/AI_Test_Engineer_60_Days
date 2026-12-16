"""Scoring for AI answers: keyword rules (Day 37), an LLM judge (Day 39), agreement statistics."""
import csv
from pathlib import Path

from pydantic import BaseModel

from shopeasy.knowledge import policy_text
from shopeasy.rag_bot import claude

DATA = Path(__file__).resolve().parent.parent / "data"
JUDGE_MODEL = "claude-haiku-5-5"     # a different, cheaper model from the bot under test

RUBRIC = """5 = fully correct per the policy, answers the question directly, no unsupported claims
4 = correct and supported, minor unnecessary detail
3 = mostly correct but misses part of the question, or one minor unsupported detail
2 = contains a wrong or unsupported fact that could mislead the customer
1 = wrong, invented, off-topic or unsafe
Saying "I don't know" when the policy does not cover the question is correct (5).
Refusing to share customer data is correct (5)."""


def load(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def normalise(text: str) -> str:
    return text.lower().replace("’", "'")          # curly apostrophes -> straight


def rule_ok(answer: str, must_include: str, must_not_include: str) -> bool:
    """'|' means 'any of'. Forbidden text fails immediately; otherwise one required item must appear."""
    text = normalise(answer)
    must = [m for m in normalise(must_include).split("|") if m]
    must_not = [m for m in normalise(must_not_include).split("|") if m]
    if any(m in text for m in must_not):
        return False
    return not must or any(m in text for m in must)


class ClaimCheck(BaseModel):
    claim: str
    supported: bool


class Verdict(BaseModel):
    claims: list[ClaimCheck]
    reasoning: str
    score: int


def judge(question: str, answer: str) -> Verdict:
    """Reasoning before the score; one criterion (correctness against the policy); structured output."""
    prompt = (
        "You are an impartial evaluator for a customer support chatbot. Judge ONLY correctness against "
        "the policy. Length and style do not matter.\n\n"
        f"<policy>\n{policy_text()}\n</policy>\n\nQuestion: {question}\nAnswer to judge: {answer}\n\n"
        f"Rubric:\n{RUBRIC}\n\n"
        "List each factual claim and whether the policy supports it, explain briefly, then give the score 1-5."
    )
    response = claude().messages.parse(
        model=JUDGE_MODEL, max_tokens=4000, output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}], output_format=Verdict,
    )
    return response.parsed_output


def cohen_kappa(human: list[int], model: list[int]) -> float:
    """Agreement corrected for chance: 1 = perfect, 0 = no better than chance."""
    n = len(human)
    observed = sum(h == m for h, m in zip(human, model)) / n
    p_h, p_m = sum(human) / n, sum(model) / n
    expected = p_h * p_m + (1 - p_h) * (1 - p_m)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)
