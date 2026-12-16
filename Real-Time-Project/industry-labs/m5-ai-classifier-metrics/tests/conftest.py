import pytest

from evaluate import load
from metrics import per_class
from ticket_classifier import LABELS


@pytest.fixture(scope="session")
def results():
    """Every golden message with the model's prediction and confidence (the model runs once per session)."""
    return load()


def slice_of(rows, language):
    return [r for r in rows if r["language"] == language]


def report_for(rows):
    return per_class([r["label"] for r in rows], [r["predicted"] for r in rows], LABELS)
