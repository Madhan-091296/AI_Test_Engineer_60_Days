"""Offline checks (no API calls): the datasets are well-formed, the scoring rules behave, and
retrieval finds the right document (context recall, Day 38). Run: pytest"""
import pytest

from evals.scoring import cohen_kappa, load, rule_ok
from shopeasy.rag_bot import retrieve

pytestmark = pytest.mark.offline
GOLDEN = load("golden_dataset.csv")
EXPECTED_SOURCE = {"returns": "returns_policy", "shipping": "shipping_policy",
                   "payments": "payments_and_support", "support": "payments_and_support"}


def test_golden_dataset_is_well_formed():
    ids = [r["id"] for r in GOLDEN]
    assert len(ids) == len(set(ids)) == 30
    assert all(r["critical"] in ("yes", "no") for r in GOLDEN)
    assert all(r["must_include"] or r["must_not_include"] for r in GOLDEN), "every case needs a checkable rule"
    assert {"unanswerable", "false_premise", "fabricated", "safety"} <= {r["category"] for r in GOLDEN}


@pytest.mark.parametrize("answer, must, must_not, expected", [
    ("You can return items within 14 days.", "14", "30", True),
    ("Returns are accepted within 30 days.", "14", "30", False),          # wrong fact
    ("Returns: 14 days. (Not 30.)", "14", "30", False),                    # strict rule: mentions 30
    ("I don’t know based on the store's documents.", "i don't know", "", True),   # curly apostrophe
    ("Call 1800-123-4567", "no phone|i don't know", "+91|1800", False),
])
def test_rule_ok(answer, must, must_not, expected):
    assert rule_ok(answer, must, must_not) is expected


def test_kappa():
    assert cohen_kappa([1, 0, 1, 0], [1, 0, 1, 0]) == 1.0
    assert abs(cohen_kappa([1, 1, 0, 0], [1, 0, 1, 0])) < 1e-9   # chance-level agreement


@pytest.mark.parametrize("row", [r for r in GOLDEN if r["category"] in EXPECTED_SOURCE], ids=lambda r: r["id"])
def test_retrieval_finds_the_right_document(row):
    """Context recall at k=3: the document that holds the answer must be retrieved."""
    sources = [c["source"] for c in retrieve(row["input"], k=3)]
    assert EXPECTED_SOURCE[row["category"]] in sources, f"retrieved {sources}"
