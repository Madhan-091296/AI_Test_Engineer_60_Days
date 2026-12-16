"""Day 39: calibrate the LLM judge against human labels (data/answers_to_rate.csv).
Run: python -m evals.calibrate_judge
"""
from evals.scoring import cohen_kappa, judge, load


def main():
    rows = load("answers_to_rate.csv")
    human, model, dangerous, noisy = [], [], [], []
    for row in rows:
        verdict = judge(row["question"], row["answer"])
        j, h = int(verdict.score >= 4), int(row["human_pass"])
        human.append(h)
        model.append(j)
        print(f"{row['id']} human={h} judge={j} (score {verdict.score})")
        if j and not h:
            dangerous.append((row["id"], verdict.reasoning))
        if h and not j:
            noisy.append((row["id"], verdict.reasoning))

    agreement = sum(a == b for a, b in zip(human, model)) / len(rows)
    print(f"\nAgreement: {agreement:.0%}   Cohen's kappa: {cohen_kappa(human, model):.2f}  (above ~0.6 is good)")
    print("\nJudge PASSED but human FAILED (dangerous: bad answers would pass the gate):")
    for item in dangerous or [("none", "")]:
        print("  ", item)
    print("\nJudge FAILED but human PASSED (noisy):")
    for item in noisy or [("none", "")]:
        print("  ", item)
    print("\nTip: A19 is correct but adds an unrelated sentence. Does your rubric treat that as a 4 or a 3?")


if __name__ == "__main__":
    main()
