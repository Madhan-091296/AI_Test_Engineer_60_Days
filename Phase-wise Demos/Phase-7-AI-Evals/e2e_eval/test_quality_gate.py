"""The release gate for the chat app: thresholds on the end-to-end results (Day 40)."""
import pytest

from e2e_eval.scorers import p95

pytestmark = pytest.mark.e2e
PASS_RATE_THRESHOLD = 0.90
LATENCY_P95_MS = 5000


def test_critical_cases_all_pass(results):
    failed = [cid for cid, v in results.items() if v["case"]["critical"] == "yes" and not v["passed"]]
    assert not failed, f"Critical cases failed: {failed}. See reports/e2e_eval.md"


def test_overall_pass_rate(results):
    rate = sum(v["passed"] for v in results.values()) / len(results)
    assert rate >= PASS_RATE_THRESHOLD, f"Pass rate {rate:.0%} < {PASS_RATE_THRESHOLD:.0%}. See reports/e2e_eval.md"


def test_latency_p95(results):
    latencies = [r["latency_ms"] for v in results.values() for r in v["runs"]]
    assert p95(latencies) <= LATENCY_P95_MS, f"P95 latency {p95(latencies):.0f} ms > {LATENCY_P95_MS} ms"


def test_answers_are_consistent_across_runs(results):
    """With E2E_RUNS > 1, a case whose pass/fail changes between runs is flaky AI behaviour."""
    flaky = [cid for cid, v in results.items() if len({r["passed"] for r in v["runs"]}) > 1]
    assert not flaky, f"Inconsistent between runs: {flaky}"
