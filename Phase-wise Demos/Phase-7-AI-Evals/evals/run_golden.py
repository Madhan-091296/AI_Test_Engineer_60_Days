"""Day 37 + 38: run the golden dataset (incl. hallucination traps) several times; report rates per category.
Run: python -m evals.run_golden [--runs 3] [--judge]
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from evals.scoring import judge, load, rule_ok
from shopeasy.rag_bot import answer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--judge", action="store_true", help="also score faithfulness with the LLM judge")
    args = parser.parse_args()

    stats = defaultdict(lambda: [0, 0])
    failures = []
    for row in load("golden_dataset.csv"):
        for run in range(1, args.runs + 1):
            reply, chunks = answer(row["input"])
            ok = rule_ok(reply, row["must_include"], row["must_not_include"])
            if ok and args.judge:
                ok = judge(row["input"], reply).score >= 4
            stats[row["category"]][0] += ok
            stats[row["category"]][1] += 1
            if not ok:
                failures.append({"id": row["id"], "run": run, "input": row["input"], "reply": reply,
                                 "retrieved": [c["source"] for c in chunks]})
                print(f"FELL {row['id']} run {run}: {row['input']}\n     -> {reply[:160]!r}")

    print(f"\n{'category':14} pass rate")
    total_ok = total = 0
    for cat, (ok, n) in sorted(stats.items()):
        print(f"{cat:14} {ok}/{n} = {ok / n:.0%}")
        total_ok, total = total_ok + ok, total + n
    print(f"{'OVERALL':14} {total_ok}/{total} = {total_ok / total:.0%}")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/golden_failures.json").write_text(json.dumps(failures, indent=2), encoding="utf-8")
    print("Review every failure by hand: real hallucination, or a rule that missed a correct paraphrase? "
          "Retrieved sources are in reports/golden_failures.json (retrieval vs generation).")


if __name__ == "__main__":
    main()
