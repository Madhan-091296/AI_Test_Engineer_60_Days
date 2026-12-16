"""Day 41: agent metrics from the Phase 6 English runner's log (no API calls).
Run after `python -m agents.english_runner --runs 3` in Phase 6:
    python -m evals.agent_metrics ../Phase-6-AI-Agents/reports/english_results.json
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ALLOWED_TOOLS = {"open_page", "list_elements", "fill", "click", "check_text", "finish_test"}


def summarise(results: list[dict]) -> dict:
    seconds = [r["seconds"] for r in results]
    by_test = defaultdict(list)
    for r in results:
        by_test[r["test"]].append(r["status"])
    return {
        "verdict_accuracy": sum(r["status"] == r["expected"] for r in results) / len(results),
        "false_passes": sum(r["status"] == "pass" and r["expected"] == "fail" for r in results),
        "inconsistent_tests": [t for t, s in by_test.items() if len(set(s)) > 1],
        "tool_errors": sum(c["result"].startswith("Error") for r in results for c in r["log"]),
        "disallowed_tools": [c["tool"] for r in results for c in r["log"] if c["tool"] not in ALLOWED_TOOLS],
        "avg_steps": statistics.mean(r["steps"] for r in results),
        "p50_seconds": statistics.median(seconds),
        "p95_seconds": statistics.quantiles(seconds, n=20, method="inclusive")[-1] if len(seconds) > 1 else seconds[0],
        "avg_tokens": statistics.mean(r["tokens"] for r in results),
    }


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "../Phase-6-AI-Agents/reports/english_results.json")
    for key, value in summarise(json.loads(path.read_text(encoding="utf-8"))).items():
        print(f"{key:20} {value:.2f}" if isinstance(value, float) else f"{key:20} {value}")
