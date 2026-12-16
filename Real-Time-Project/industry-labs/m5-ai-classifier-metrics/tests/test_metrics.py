"""Unit tests for the metric code itself: test your measuring tape before you trust its numbers."""
from metrics import accuracy, confusion_matrix, macro_f1, per_class

LABELS = ["spam", "ham"]
ACTUAL = ["spam", "spam", "spam", "ham", "ham", "ham", "ham", "ham"]
PREDICTED = ["spam", "spam", "ham", "spam", "ham", "ham", "ham", "ham"]
# spam: TP 2, FN 1, FP 1  -> precision 2/3, recall 2/3


def test_confusion_matrix():
    assert confusion_matrix(ACTUAL, PREDICTED, LABELS) == {"spam": {"spam": 2, "ham": 1}, "ham": {"spam": 1, "ham": 4}}


def test_precision_recall_f1_by_hand():
    spam = per_class(ACTUAL, PREDICTED, LABELS)["spam"]
    assert round(spam["precision"], 3) == 0.667 and round(spam["recall"], 3) == 0.667 and round(spam["f1"], 3) == 0.667
    ham = per_class(ACTUAL, PREDICTED, LABELS)["ham"]
    assert ham["precision"] == 0.8 and ham["recall"] == 0.8


def test_accuracy_and_macro_f1():
    assert accuracy(ACTUAL, PREDICTED) == 0.75
    assert round(macro_f1(per_class(ACTUAL, PREDICTED, LABELS)), 3) == round((2 / 3 + 0.8) / 2, 3)


def test_a_class_never_predicted_has_zero_precision_not_a_crash():
    assert per_class(["a", "b"], ["a", "a"], ["a", "b"])["b"]["precision"] == 0.0
