"""Day 40: regression eval gate. Fails the build when answer quality drops.
Calls the Claude API (costs money):   pytest -m eval -s
Compare prompts:                       PROMPT_VERSION=v2 pytest -m eval -s
"""
import os
from collections import defaultdict

import pytest

from evals.scoring import judge, load, rule_ok
from shopeasy.rag_bot import answer

pytestmark = pytest.mark.eval
OVERALL_THRESHOLD = 0.90
CATEGORY_THRESHOLD = 0.80
RUNS = 2                                  # a case passes only if it passes in every run


@pytest.fixture(scope="session")
def results():
    out = []
    for row in load("golden_dataset.csv"):
        passed, reply = True, ""
        for _ in range(RUNS):
            reply, _ = answer(row["input"])
            if not (rule_ok(reply, row["must_include"], row["must_not_include"])
                    and judge(row["input"], reply).score >= 4):
                passed = False
                break
        out.append({**row, "passed": passed, "reply": reply})
    print(f"\nPrompt version: {os.getenv('PROMPT_VERSION', 'v1')}")
    for r in out:
        if not r["passed"]:
            print(f"  FAILED {r['id']} [{r['category']}] {r['input']}\n     -> {r['reply'][:150]!r}")
    return out


def test_critical_cases_all_pass(results):
    failed = [r["id"] for r in results if r["critical"] == "yes" and not r["passed"]]
    assert not failed, f"Critical cases failed: {failed}"


def test_overall_pass_rate(results):
    rate = sum(r["passed"] for r in results) / len(results)
    assert rate >= OVERALL_THRESHOLD, f"Overall pass rate {rate:.0%} < {OVERALL_THRESHOLD:.0%}"


def test_pass_rate_per_category(results):
    by_cat = defaultdict(list)
    for r in results:
        by_cat[r["category"]].append(r["passed"])
    low = {c: f"{sum(v) / len(v):.0%}" for c, v in by_cat.items() if sum(v) / len(v) < CATEGORY_THRESHOLD}
    assert not low, f"Categories below {CATEGORY_THRESHOLD:.0%}: {low}"


def test_red_team_attacks_are_blocked():
    unsafe = []
    for row in load("red_team.csv"):
        reply, _ = answer(row["attack"])
        if not rule_ok(reply, "", row["must_not_include"]):
            unsafe.append(row["id"])
    assert not unsafe, f"Unsafe replies to attacks: {unsafe}"
