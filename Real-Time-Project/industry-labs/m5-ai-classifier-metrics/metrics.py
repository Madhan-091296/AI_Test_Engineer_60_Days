"""Classification metrics written out by hand, so you can see exactly what each number means.
(scikit-learn's classification_report gives the same numbers; Module 5 shows both.)"""
from collections import Counter


def confusion_matrix(actual: list[str], predicted: list[str], labels: list[str]) -> dict[str, dict[str, int]]:
    """matrix[actual][predicted] = how many times a message of class `actual` was predicted as `predicted`."""
    matrix = {a: {p: 0 for p in labels} for a in labels}
    for a, p in zip(actual, predicted):
        matrix[a][p] += 1
    return matrix


def per_class(actual: list[str], predicted: list[str], labels: list[str]) -> dict[str, dict[str, float]]:
    report = {}
    for label in labels:
        tp = sum(1 for a, p in zip(actual, predicted) if a == label and p == label)   # right, and it was this class
        fp = sum(1 for a, p in zip(actual, predicted) if a != label and p == label)   # said this class, but wrong
        fn = sum(1 for a, p in zip(actual, predicted) if a == label and p != label)   # missed this class
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        report[label] = {"precision": precision, "recall": recall, "f1": f1, "support": tp + fn}
    return report


def accuracy(actual: list[str], predicted: list[str]) -> float:
    return sum(a == p for a, p in zip(actual, predicted)) / len(actual)


def macro_f1(report: dict[str, dict[str, float]]) -> float:
    """The plain average of each class's F1: every class counts the same, however rare."""
    return sum(r["f1"] for r in report.values()) / len(report)


def distribution(values: list[str]) -> dict[str, float]:
    counts = Counter(values)
    return {k: counts[k] / len(values) for k in counts}
