"""Fixtures for end-to-end evaluation of the ShopEasy chat app through its API and its UI (Day 40)."""
import csv
import json
import os
from pathlib import Path

import pytest
import requests

from chat_app.server import start
from e2e_eval.scorers import p95, score

ROOT = Path(__file__).resolve().parent.parent
RUNS = int(os.getenv("E2E_RUNS", "1"))          # use 3 for a real LLM backend: answers vary between runs


def load_cases() -> list[dict]:
    with open(ROOT / "data" / "e2e_cases.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="session")
def app_url():
    """Start the app under test. Set CHAT_URL to test an app that is already deployed instead."""
    if os.getenv("CHAT_URL"):
        yield os.environ["CHAT_URL"].rstrip("/")
        return
    server, url = start(os.getenv("CHAT_BACKEND", "demo"))
    yield url
    server.shutdown()


@pytest.fixture(scope="session")
def results(app_url):
    """Ask every case through the API (RUNS times), score every answer, save a report. Called once per session."""
    out = {}
    for case in load_cases():
        runs = []
        for _ in range(RUNS):
            r = requests.post(f"{app_url}/api/chat", json={"message": case["question"]}, timeout=60)
            r.raise_for_status()
            body = r.json()
            runs.append({"answer": body["answer"], "latency_ms": body["latency_ms"], **score(case, body["answer"])})
        out[case["id"]] = {"case": case, "runs": runs, "passed": all(x["passed"] for x in runs)}
    _write_report(out)
    return out


def _write_report(out: dict):
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "e2e_eval.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    latencies = [r["latency_ms"] for v in out.values() for r in v["runs"]]
    lines = ["# End-to-end eval report", "", f"Backend: {os.getenv('CHAT_URL') or os.getenv('CHAT_BACKEND', 'demo')}  ",
             f"Pass rate: {sum(v['passed'] for v in out.values())}/{len(out)}  ", f"Latency P95: {p95(latencies):.0f} ms", "",
             "| ID | Question | Answer | Rules | Similarity | Passed |", "| --- | --- | --- | --- | --- | --- |"]
    for cid, v in out.items():
        r = v["runs"][-1]
        lines.append(f"| {cid} | {v['case']['question']} | {r['answer'][:90]} | {r['rules']} | {r['similarity']} | "
                     f"{'yes' if v['passed'] else '**NO**'} |")
    (reports / "e2e_eval.md").write_text("\n".join(lines), encoding="utf-8")
