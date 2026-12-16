"""Drift: is this week's traffic still like the data we tested the model on?

    python drift.py

The model was evaluated on golden_tickets.csv. If real messages change (a new topic, a new language mix),
last month's good scores no longer describe today's quality, even though the model did not change.
"""
import csv
import math
from pathlib import Path

from metrics import distribution
from ticket_classifier import predict

DATA = Path(__file__).parent / "data"
PSI_ALERT = 0.2            # common rule of thumb: < 0.1 stable, 0.1 to 0.2 watch, > 0.2 significant drift


def psi(expected: dict[str, float], actual: dict[str, float]) -> float:
    """Population Stability Index: how far two distributions have moved apart."""
    total = 0.0
    for key in set(expected) | set(actual):
        e, a = max(expected.get(key, 0), 1e-4), max(actual.get(key, 0), 1e-4)   # avoid log(0)
        total += (a - e) * math.log(a / e)
    return total


def read(name: str) -> list[dict]:
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def drift_report() -> dict:
    golden, week = read("golden_tickets.csv"), read("production_week.csv")
    g_pred = [predict(r["text"]) for r in golden]
    w_pred = [predict(r["text"]) for r in week]
    return {
        "language_psi": psi(distribution([r["language"] for r in golden]), distribution([r["language"] for r in week])),
        "predicted_label_psi": psi(distribution([p.label for p in g_pred]), distribution([p.label for p in w_pred])),
        "unsure_rate_golden": sum(p.confidence < 0.5 for p in g_pred) / len(g_pred),
        "unsure_rate_week": sum(p.confidence < 0.5 for p in w_pred) / len(w_pred),
        "week_language_mix": distribution([r["language"] for r in week]),
        "week_labels": distribution([p.label for p in w_pred]),
    }


if __name__ == "__main__":
    r = drift_report()
    print(f"language mix this week     : {', '.join(f'{k} {v:.0%}' for k, v in sorted(r['week_language_mix'].items()))}")
    print(f"predicted labels this week : {', '.join(f'{k} {v:.0%}' for k, v in sorted(r['week_labels'].items()))}")
    print(f"PSI language mix           : {r['language_psi']:.2f}  {'DRIFT' if r['language_psi'] > PSI_ALERT else 'ok'}")
    print(f"PSI predicted labels       : {r['predicted_label_psi']:.2f}  {'DRIFT' if r['predicted_label_psi'] > PSI_ALERT else 'ok'}")
    print(f"unsure predictions (<0.5)  : golden {r['unsure_rate_golden']:.0%} -> this week {r['unsure_rate_week']:.0%}")
