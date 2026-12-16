"""Eval metrics (Module 9). Rule checks and retrieval metrics need no LLM; judges use a different, small model."""
import csv
from pathlib import Path

from copilot import config
from copilot.llm import LLM
from copilot.rag.index import retrieve
from copilot.schemas import CoverageVerdict, JudgeVerdict, TestSuite

EVAL_DATA = Path(__file__).resolve().parent.parent / "data" / "evals"


def load(name: str) -> list[dict]:
    with open(EVAL_DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def norm(text: str) -> str:
    return text.lower().replace("’", "'")


def rule_ok(answer: str, must_include: str, must_not_include: str) -> bool:
    """'|' means any of. Forbidden text fails at once; otherwise one required item must appear."""
    text = norm(answer)
    must = [m for m in norm(must_include).split("|") if m]
    must_not = [m for m in norm(must_not_include).split("|") if m]
    return not any(m in text for m in must_not) and (not must or any(m in text for m in must))


def retrieval_recall(rows: list[dict], k: int = config.RETRIEVAL_K) -> tuple[float, list[str]]:
    """Context recall at k: share of answerable questions whose expected chunk is retrieved. No LLM."""
    targets = [r for r in rows if r["expected_chunk"]]
    misses = [r["id"] for r in targets if r["expected_chunk"] not in [c["id"] for c in retrieve(r["question"], k)]]
    return 1 - len(misses) / len(targets), misses


def judge_answer(llm: LLM, question: str, answer: str, references: str) -> JudgeVerdict | None:
    user = f"<references>\n{references}\n</references>\n\nQuestion: {question}\nAnswer to judge: {answer}"
    return llm.structured("judge_correctness", "judge_correctness", user, JudgeVerdict, model=config.SMALL_MODEL)


def judge_coverage(llm: LLM, requirement: str, conditions: list[str], suite: TestSuite) -> CoverageVerdict | None:
    cases = "\n".join(f"- {t.title}: {' / '.join(t.steps)} => {t.expected_result}" for t in suite.test_cases)
    user = (f"<requirement>\n{requirement}\n</requirement>\n\nReference conditions:\n"
            + "\n".join(f"- {c}" for c in conditions) + f"\n\nGenerated test cases:\n{cases}")
    return llm.structured("judge_coverage", "judge_coverage", user, CoverageVerdict, model=config.SMALL_MODEL)


def cohen_kappa(human: list[int], model: list[int]) -> float:
    n = len(human)
    observed = sum(h == m for h, m in zip(human, model)) / n
    p_h, p_m = sum(human) / n, sum(model) / n
    expected = p_h * p_m + (1 - p_h) * (1 - p_m)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)
