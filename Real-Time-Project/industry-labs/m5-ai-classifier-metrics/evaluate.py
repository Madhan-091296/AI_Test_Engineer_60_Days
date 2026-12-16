"""Evaluate the ticket classifier on the golden dataset and print a quality report.

    python evaluate.py                 # the full report
    python evaluate.py --errors        # also list every wrong prediction (read them: that is where you learn)
"""
import argparse
import csv
from pathlib import Path

from metrics import accuracy, confusion_matrix, macro_f1, per_class
from ticket_classifier import LABELS, predict

GOLDEN = Path(__file__).parent / "data" / "golden_tickets.csv"


def load(path: Path = GOLDEN) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        p = predict(row["text"])
        row["predicted"], row["confidence"] = p.label, p.confidence
    return rows


def print_report(rows: list[dict], title: str) -> None:
    actual = [r["label"] for r in rows]
    predicted = [r["predicted"] for r in rows]
    report = per_class(actual, predicted, LABELS)
    print(f"\n== {title}: {len(rows)} messages")
    print(f"{'class':10} {'precision':>9} {'recall':>7} {'f1':>6} {'support':>8}")
    for label, r in report.items():
        print(f"{label:10} {r['precision']:9.2f} {r['recall']:7.2f} {r['f1']:6.2f} {r['support']:8d}")
    print(f"accuracy {accuracy(actual, predicted):.2f}   macro F1 {macro_f1(report):.2f}")


def print_confusion(rows: list[dict]) -> None:
    matrix = confusion_matrix([r["label"] for r in rows], [r["predicted"] for r in rows], LABELS)
    print("\n== Confusion matrix (rows = actual, columns = predicted)")
    print(" " * 10 + "".join(f"{p:>10}" for p in LABELS))
    for a in LABELS:
        print(f"{a:10}" + "".join(f"{matrix[a][p]:>10}" for p in LABELS))


def print_thresholds(rows: list[dict]) -> None:
    """Below the threshold, the ticket goes to a human instead of being routed automatically."""
    print("\n== Confidence threshold: automatic routing vs. human review")
    print(f"{'threshold':>9} {'automated':>10} {'accuracy of automated':>22} {'to humans':>10}")
    for t in (0.0, 0.5, 0.7, 0.8, 0.9):
        auto = [r for r in rows if r["confidence"] >= t]
        acc = accuracy([r["label"] for r in auto], [r["predicted"] for r in auto]) if auto else 0.0
        print(f"{t:9.1f} {len(auto) / len(rows):10.0%} {acc:22.2f} {len(rows) - len(auto):10d}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--errors", action="store_true")
    args = parser.parse_args()
    rows = load()
    print_report(rows, "All messages")
    print_confusion(rows)
    for language in ("en", "hinglish"):
        print_report([r for r in rows if r["language"] == language], f"Slice: {language}")
    print_thresholds(rows)
    if args.errors:
        print("\n== Wrong predictions")
        for r in rows:
            if r["label"] != r["predicted"]:
                print(f"#{r['id']:>3} [{r['language']}] actual={r['label']:9} predicted={r['predicted']:9} "
                      f"conf={r['confidence']:.2f}  {r['text']}")


if __name__ == "__main__":
    main()
