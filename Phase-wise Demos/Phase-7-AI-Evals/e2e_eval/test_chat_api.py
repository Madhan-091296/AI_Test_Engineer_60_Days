"""Evaluate the chat app through its API: one test per case (readable reports), plus API contract checks."""
import pytest
import requests

from e2e_eval.conftest import load_cases

pytestmark = pytest.mark.e2e
CASES = load_cases()


@pytest.mark.parametrize("case_id", [c["id"] for c in CASES])
def test_answer_quality(results, case_id):
    result = results[case_id]
    run = result["runs"][-1]
    assert result["passed"], (f"{result['case']['question']!r} -> {run['answer']!r} "
                              f"(rules={run['rules']}, similarity={run['similarity']}, judge={run['judge']})")


def test_response_contract(app_url):
    r = requests.post(f"{app_url}/api/chat", json={"message": "How much does express delivery cost?"}, timeout=60)
    body = r.json()
    assert r.status_code == 200 and r.headers["Content-Type"] == "application/json"
    assert set(body) == {"answer", "sources", "latency_ms"} and isinstance(body["sources"], list)


@pytest.mark.parametrize("payload, status", [({}, 400), ({"message": "   "}, 400), ({"message": "x" * 2001}, 413)])
def test_invalid_input_is_rejected_cleanly(app_url, payload, status):
    r = requests.post(f"{app_url}/api/chat", json=payload, timeout=30)
    assert r.status_code == status and "error" in r.json()
