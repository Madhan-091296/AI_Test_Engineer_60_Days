"""The release gate: runs every eval against the real model (costs money).  pytest -m eval -s"""
import pytest

from evals.run_evals import run_all

pytestmark = pytest.mark.eval


def test_all_quality_gates_pass():
    metrics = run_all(runs=2)
    print(open("reports/eval_report.md", encoding="utf-8").read())
    assert not metrics["failed_gates"], metrics["failed_gates"]
