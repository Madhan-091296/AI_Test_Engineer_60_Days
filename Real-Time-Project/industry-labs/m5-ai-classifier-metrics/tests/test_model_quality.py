"""Quality gates: the release criteria for the ticket router, written as tests.
Each number was agreed with the support team; a model version that misses one does not ship."""
import json
from pathlib import Path

import pytest

from conftest import report_for, slice_of
from metrics import accuracy, macro_f1

BASELINE = json.loads((Path(__file__).parents[1] / "baseline.json").read_text())


def test_golden_set_is_balanced_and_big_enough(results):
    """A gate is only as good as its data: every class and every language must be represented."""
    assert len(results) >= 60
    for label, r in report_for(results).items():
        assert r["support"] >= 10, f"only {r['support']} examples of {label}"
    assert len(slice_of(results, "hinglish")) >= 20


def test_overall_accuracy(results):
    assert accuracy([r["label"] for r in results], [r["predicted"] for r in results]) >= 0.90


def test_macro_f1(results):
    """Macro F1 treats every team equally, so a weak small class cannot hide behind a big one."""
    assert macro_f1(report_for(results)) >= 0.85


def test_refund_recall(results):
    """Missing a refund request is the costliest mistake (an angry customer, a chargeback): recall matters most."""
    assert report_for(results)["refund"]["recall"] >= 0.80


def test_payment_precision(results):
    """Tickets wrongly sent to the payments team waste a specialist's time: precision matters here."""
    assert report_for(results)["payment"]["precision"] >= 0.90


@pytest.mark.parametrize("label", BASELINE["f1"])
def test_no_regression_against_production_model(results, label):
    new = report_for(results)[label]["f1"]
    old = BASELINE["f1"][label]
    assert new >= old - BASELINE["tolerance"], f"{label} F1 fell from {old:.2f} to {new:.2f}"


def test_confident_predictions_are_reliable(results):
    """If we auto-route only confident tickets (>= 0.5), those must be right at least 95% of the time."""
    confident = [r for r in results if r["confidence"] >= 0.5]
    assert accuracy([r["label"] for r in confident], [r["predicted"] for r in confident]) >= 0.95
    assert len(confident) / len(results) >= 0.70, "too few tickets would be automated to be worth it"


@pytest.mark.xfail(strict=True, reason="BUG-AI-01: Hinglish accuracy is 10 points below English (0.85 vs 0.95)")
def test_hinglish_is_as_good_as_english(results):
    en = slice_of(results, "en")
    hi = slice_of(results, "hinglish")
    gap = accuracy([r["label"] for r in en], [r["predicted"] for r in en]) - \
        accuracy([r["label"] for r in hi], [r["predicted"] for r in hi])
    assert gap <= 0.05, f"accuracy gap English vs Hinglish is {gap:.2f}"


@pytest.mark.xfail(strict=True, reason="BUG-AI-02: Hinglish refund requests are missed half the time")
def test_hinglish_refund_recall(results):
    assert report_for(slice_of(results, "hinglish"))["refund"]["recall"] >= 0.80
