"""Scoring layers for end-to-end evaluation (Day 40). Cheap and deterministic first, AI judge last.

  1. rules       must / must-not include (instant, free, strict)
  2. similarity  meaning-based similarity to a reference answer (local embedding model, free, catches paraphrases)
  3. judge       optional LLM-as-a-judge (Day 39) for correctness; set E2E_JUDGE=1 (costs money)
  4. latency     response time from the API (and the UI)
"""
import os
from functools import lru_cache

import numpy as np

from evals.scoring import rule_ok

SIMILARITY_THRESHOLD = 0.60     # tune on your own data: check where correct and wrong answers fall


@lru_cache(maxsize=1)
def _embedder():
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
    return DefaultEmbeddingFunction()           # small local model (all-MiniLM-L6-v2), no API calls


def similarity(answer: str, reference: str) -> float:
    """Cosine similarity of the two texts' embeddings: 1.0 = same meaning, around 0 = unrelated."""
    a, b = (np.array(v, dtype=float) for v in _embedder()([answer, reference]))
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def judge_score(question: str, answer: str) -> int | None:
    if os.getenv("E2E_JUDGE") != "1":
        return None
    from evals.scoring import judge
    return judge(question, answer).score


def score(case: dict, answer: str) -> dict:
    """All layers for one answer. A case passes when the rules pass, the meaning matches the reference,
    and (if enabled) the judge scores it 4 or 5."""
    rules = rule_ok(answer, case["must_include"], case["must_not_include"])
    sim = similarity(answer, case["reference_answer"])
    judged = judge_score(case["question"], answer)
    passed = rules and sim >= SIMILARITY_THRESHOLD and (judged is None or judged >= 4)
    return {"rules": rules, "similarity": round(sim, 3), "judge": judged, "passed": passed}


def p95(values: list[float]) -> float:
    return float(np.percentile(values, 95)) if values else 0.0
