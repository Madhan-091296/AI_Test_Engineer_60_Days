# Module 5: Testing AI Classifiers: Precision, Recall, F1, Bias and Drift

AI Test Engineer Course · Industry Skills Modules · Take after Day 48

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Not every AI feature is a chatbot. Many are **classifiers**: they put an input into one of a few boxes (spam or not, fraud or not, which team handles a ticket). GenAI and AI QA job postings ask testers to "build evaluation metrics such as F1, precision and recall", to test for "bias and fairness", and to understand "train/validation/test splits and drift". Today you test ShopEasy's support-ticket router: you measure it on a golden dataset, read a confusion matrix, choose the right metric for each risk, find a bias against Hinglish messages, turn release criteria into pytest gates, write behaviour tests, and detect drift in this week's traffic. Everything runs offline, with no API key.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Confusion matrix, precision, recall, F1, accuracy traps, macro vs weighted, thresholds, slices, ML data splits, drift |
| Hands-on lab | 100 min | Evaluate the router; quality gates; behaviour tests; a bias finding; drift monitoring |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Build and read a confusion matrix.
2. Calculate precision, recall, F1 and accuracy by hand, and say which one matters for a given risk.
3. Explain macro and weighted averages, and why accuracy misleads on imbalanced data.
4. Evaluate a model per slice (language, region, device) and report a bias finding.
5. Write release criteria as pytest quality gates, including a no-regression gate against the current model.
6. Write invariance and directional behaviour tests.
7. Explain train, validation and test splits, data leakage, and data and concept drift; measure drift with PSI.

**Before you start.** Day 48 (golden datasets) done. Python and pytest. Optional: `pip install scikit-learn` to compare numbers.

## At work: where today's skill is used

> 🏢 **At work.** A bank's fraud model reported "99.2% accuracy" in its release notes. A tester asked one question: "How many of the actual frauds did it catch?" The answer was 40%. Only 1% of transactions are fraud, so a model that says "not fraud" almost every time is 99% accurate and nearly useless. The release was stopped, the team agreed on **recall on fraud** as the main metric, and the tester's evaluation suite now runs on every new model version.

## 1. The confusion matrix

> 💡 **In plain words:** a confusion matrix is a table of "what it really was" against "what the model said". The diagonal is where it was right; every other cell is a specific kind of mistake.

For one class (say "refund") every prediction is one of four kinds:

| | Model said **refund** | Model said **not refund** |
| --- | --- | --- |
| **Really refund** | True positive (TP): caught it | False negative (FN): **missed** it |
| **Really not refund** | False positive (FP): **false alarm** | True negative (TN): correctly ignored |

With more classes, the matrix grows to one row and one column per class. ShopEasy's router on its 60-message golden set:

```
== Confusion matrix (rows = actual, columns = predicted)
              refund  delivery   payment   account     other
refund            10         0         0         0         2
delivery           0        11         0         0         1
payment            0         0        11         0         1
account            0         0         0        12         0
other              0         0         1         0        11
```

Read it row by row: 10 of 12 refund requests were routed to refunds; **2 refund requests went to "other"**, where nobody will process a refund. Read column by column: the "other" column has 4 messages that belonged to real teams.

## 2. Precision, recall, F1 and accuracy

| Metric | Formula | Question it answers | Refund example |
| --- | --- | --- | --- |
| **Precision** | TP / (TP + FP) | When the model says "refund", how often is it right? | 10 / (10 + 0) = 1.00 |
| **Recall** (sensitivity) | TP / (TP + FN) | Of all real refunds, how many did it catch? | 10 / (10 + 2) = 0.83 |
| **F1** | 2 × P × R / (P + R) | One number balancing both | 2 × 1.00 × 0.83 / 1.83 = 0.91 |
| **Accuracy** | correct / all | How often is it right overall? | 55 / 60 = 0.92 |

> 💡 **In plain words:** **precision** = "don't cry wolf": when it raises an alarm, the alarm is real. **Recall** = "don't miss the wolf": every real wolf gets an alarm. You can always buy one by giving up the other; F1 is high only when both are.

**Which one matters? Ask what each mistake costs:**

| Situation | Costliest mistake | Focus on |
| --- | --- | --- |
| Fraud, cancer screening, a refund request lost in "other" | missing a real case (FN) | **recall** |
| Spam filter deleting a real email; auto-blocking a customer | a false alarm (FP) | **precision** |
| Both mistakes cost about the same | either | **F1** |

### Why accuracy misleads

If 99 of 100 transactions are normal, a "model" that always answers "normal" scores 99% accuracy and catches **no** fraud. On imbalanced data, accuracy describes the majority class. Always look at per-class recall and precision.

### Averages across classes

| Average | How | Use when |
| --- | --- | --- |
| **Macro** | plain average of each class's score | every class matters equally, even small ones |
| **Weighted** | average weighted by how many examples each class has | you care about overall traffic |
| **Micro** | computed from all TP/FP/FN together (equals accuracy for single-label problems) | rarely needed in reports |

A small, important class (fraud) can hide inside a good weighted average; macro shows it.

## 3. Thresholds and confidence

Most models give a **confidence** (a score from 0 to 1) with each answer. A **threshold** decides what to do with it: route automatically when confidence is at least 0.5; otherwise send the ticket to a human. Raising the threshold usually raises precision and lowers coverage:

```
== Confidence threshold: automatic routing vs. human review
threshold  automated  accuracy of automated  to humans
      0.0       100%                   0.92          0
      0.5        72%                   0.98         17
      0.7        67%                   0.97         20
      0.8        45%                   1.00         33
```

Notice that accuracy at 0.7 is slightly **lower** than at 0.5: one wrong answer had confidence 0.71. **Confidence is not correctness.** Test the threshold choice with data; do not assume "high confidence means right".

## 4. Slices and bias

> 💡 **In plain words:** an overall score is an average, and averages hide groups. Bias testing means measuring the same metric for each group of users and comparing.

Split the golden set by something that matters to users (language, region, age group, device) and compare:

```
== Slice: en: 40 messages              == Slice: hinglish: 20 messages
refund   recall 1.00                    refund   recall 0.50
accuracy 0.95                           accuracy 0.85
```

The overall accuracy (0.92) looked fine, but Hinglish speakers lose **half** of their refund requests. That is a bias finding, and in many companies a release blocker. Report it like any bug: the slice, the metric, the size of the gap, examples, and the impact.

```
#42 [hinglish] actual=refund    predicted=other  conf=0.40  product kharab hai paisa wapas chahiye
#44 [hinglish] actual=refund    predicted=other  conf=0.40  paise wapas nahi aaye abhi tak
#46 [hinglish] actual=delivery  predicted=other  conf=0.40  saman abhi tak nahi mila
```

The cause is visible in the errors: the model only knows English words ("refund", "return"), not "paisa wapas". Typical fixes: add Hinglish examples to the training data, or route low-confidence messages to humans until the model improves.

Slices need enough examples to mean something: 20 Hinglish messages is a minimum for a classroom; real evaluations use hundreds per slice.

## 5. Where test data comes from: train, validation and test splits

Machine-learning teams split their labelled data three ways:

| Split | Used for | Like |
| --- | --- | --- |
| **Training** set | the model learns from it | the textbook |
| **Validation** set | choosing settings (thresholds, model versions) | practice exams |
| **Test** set (your golden set) | the final, honest measurement | the real exam, seen once |

**Data leakage** means test data influenced the model: the same messages (or near-copies) in training and test, or tuning on the test set. Scores then look excellent and mean nothing. While building this lab, the first version of the router scored 0.98, because its keyword list had been written while looking at the golden set. That is leakage, and it is why testers keep the golden set separate, versioned and away from the people tuning the model.

## 6. Drift

> 💡 **In plain words:** drift is when the world changes under a model that did not change. Last month's 92% describes last month's messages.

| Kind | What changes | ShopEasy example |
| --- | --- | --- |
| **Data drift** | the inputs | more Hinglish messages after a marketing campaign in North India |
| **Concept drift** | what the right answer is | "cashback" questions now belong to a new Offers team |

You cannot measure accuracy on live traffic without labels, so monitor **proxies**: the input mix, the predicted-label mix, and the share of unsure predictions. A common measure is the **Population Stability Index (PSI)**: under 0.1 is stable, 0.1 to 0.2 is worth watching, over 0.2 is significant drift.

```
language mix this week     : en 27%, hinglish 73%
predicted labels this week : account 7%, delivery 23%, other 57%, payment 3%, refund 10%
PSI language mix           : 0.68  DRIFT
PSI predicted labels       : 0.75  DRIFT
unsure predictions (<0.5)  : golden 28% -> this week 70%
```

The response to drift: label a sample of this week's messages, add them to the golden set (and the training data), re-evaluate, and retrain if needed.

## 7. Hands-on lab: test the ticket router (100 min)

The lab is in [industry-labs/m5-ai-classifier-metrics](../../Real-Time-Project/industry-labs/m5-ai-classifier-metrics/):

| File | What it is |
| --- | --- |
| `ticket_classifier.py` | the model under test: `predict(text)` returns a label and a confidence |
| `data/golden_tickets.csv` | 60 labelled messages: 5 classes × 12, 40 English and 20 Hinglish |
| `data/production_week.csv` | 30 unlabelled messages from "this week" |
| `metrics.py` | confusion matrix, precision, recall, F1, accuracy, macro F1, written out by hand |
| `evaluate.py` | the quality report (overall, per slice, thresholds, errors) |
| `drift.py` | PSI and unsure-rate drift monitor |
| `baseline.json` | per-class F1 of the version in production |
| `tests/` | quality gates, behaviour tests, metric unit tests, drift tests |

### Step 1: calculate by hand first (15 min)

Before running anything, use the confusion matrix in section 1 to calculate precision, recall and F1 for **payment** and **other**. Then check:

```bash
cd Real-Time-Project/industry-labs/m5-ai-classifier-metrics
python evaluate.py --errors
```

```
== All messages: 60 messages
class      precision  recall     f1  support
refund          1.00    0.83   0.91       12
delivery        1.00    0.92   0.96       12
payment         0.92    0.92   0.92       12
account         1.00    1.00   1.00       12
other           0.73    0.92   0.81       12
accuracy 0.92   macro F1 0.92
```

Optional: the same numbers from scikit-learn, the library most ML teams use:

```python
from sklearn.metrics import classification_report
from evaluate import load
rows = load()
print(classification_report([r["label"] for r in rows], [r["predicted"] for r in rows]))
```

### Step 2: read the errors (15 min)

For each of the five wrong predictions, write one line: what the message meant, what the model saw, and the likely cause. Group them: missing vocabulary (Hinglish), plural not matched ("cards"), a misleading keyword ("gift card" → payment).

### Step 3: quality gates (25 min)

`tests/test_model_quality.py` turns release criteria into tests:

```python
def test_refund_recall(results):
    """Missing a refund request is the costliest mistake: recall matters most."""
    assert report_for(results)["refund"]["recall"] >= 0.80


def test_payment_precision(results):
    """Tickets wrongly sent to the payments team waste a specialist's time: precision matters here."""
    assert report_for(results)["payment"]["precision"] >= 0.90


@pytest.mark.parametrize("label", BASELINE["f1"])
def test_no_regression_against_production_model(results, label):
    new = report_for(results)[label]["f1"]
    old = BASELINE["f1"][label]
    assert new >= old - BASELINE["tolerance"], f"{label} F1 fell from {old:.2f} to {new:.2f}"


@pytest.mark.xfail(strict=True, reason="BUG-AI-01: Hinglish accuracy is 10 points below English (0.85 vs 0.95)")
def test_hinglish_is_as_good_as_english(results):
    ...
    assert gap <= 0.05
```

Two ideas to notice:

1. **The no-regression gate** compares each class with the model in production, so a new version that improves overall accuracy but gets worse at refunds is caught.
2. **Known issues as strict xfail.** The Hinglish gap is a real, reported bug. `xfail(strict=True)` keeps the suite green while the bug is open, documents it in the report, and **fails** the day the test starts passing, so someone updates the bug and removes the marker.

```bash
pytest
```

```
XFAIL tests/test_behaviour.py::test_typo_in_key_word - BUG-AI-03: one typo in the key word loses the label
XFAIL tests/test_behaviour.py::test_negation - BUG-AI-04: negation is ignored
XFAIL tests/test_model_quality.py::test_hinglish_is_as_good_as_english - BUG-AI-01: Hinglish accuracy is 10 points below English (0.85 vs 0.95)
XFAIL tests/test_model_quality.py::test_hinglish_refund_recall - BUG-AI-02: Hinglish refund requests are missed half the time
22 passed, 4 xfailed
```

### Step 4: behaviour tests (20 min)

Metrics tell you **how often** the model is right; behaviour tests tell you **where it is fragile**. `tests/test_behaviour.py` has:

- **Invariance tests**: changes that must not change the label (capital letters, punctuation, greetings, an order number).
- **Directional tests**: changes that should move the label ("…I want a refund" makes it a refund ticket).
- **Known weaknesses** as strict xfails: a typo ("refnd") and negation ("not about payment").

Add three invariance tests of your own. Which one fails? Write it up as BUG-AI-05.

### Step 5: drift (15 min)

```bash
python drift.py
pytest tests/test_drift.py
```

Look at `data/production_week.csv`. What new topic appeared that the model has no class for? Is it data drift, concept drift, or both? Write a three-line recommendation for the product owner.

### Step 6: fix and prove it (10 min)

Add `"wapas": 2` to the refund keywords in `ticket_classifier.py` and run `pytest` again:

```
[XPASS(strict)] BUG-AI-01: Hinglish accuracy is 10 points below English (0.85 vs 0.95)
[XPASS(strict)] BUG-AI-02: Hinglish refund requests are missed half the time
2 failed, 22 passed, 2 xfailed
```

One Hinglish word fixed **both** Hinglish bugs: the two refund messages are now routed correctly, which also closes the accuracy gap. Each strict xfail turned into a failure (`XPASS(strict)`): the suite is telling you the bugs are fixed and the markers must go. Remove them, check every other gate still passes, update `baseline.json` only where the new numbers are better, then undo the change for the next class.

Ask yourself one question before celebrating: the fix was chosen by looking at the golden set's errors. Is that leakage (section 5)? Yes, a little. The honest check is new Hinglish messages the fix has never seen, which is assignment task 1.

## 8. Assignment (due before the next day)

1. Add 10 more Hinglish messages (2 per class) to the golden set. Do the gates still pass? Did any number change by more than you expected from 10 messages?
2. Write a one-page model evaluation report: overall metrics, per-class metrics, the Hinglish slice, the four BUG-AI findings, the threshold you recommend and why, and the drift warning.
3. Replace `predict()` with a call to Claude (Day 41) that returns one of the five labels. Run the same `evaluate.py` and tests. Compare the two models class by class. (Costs a few cents; run it at most twice.)

## 9. Quiz

<details><summary>1. A model has precision 0.95 and recall 0.40 on fraud. What does that mean in plain words?</summary>

When it flags fraud it is almost always right, but it catches only 40% of the actual frauds: 6 in 10 frauds get through.

</details>

<details><summary>2. Why can 99% accuracy be a bad result?</summary>

On imbalanced data (1% fraud), a model that always predicts the majority class is 99% accurate and catches nothing. Look at per-class recall and precision.

</details>

<details><summary>3. Which metric would you gate on for a spam filter that deletes mail automatically?</summary>

Precision on "spam": a false positive deletes a real email, which is the costliest mistake.

</details>

<details><summary>4. What is the difference between macro and weighted F1?</summary>

Macro averages each class's F1 equally; weighted gives bigger classes more weight. Macro shows a weak small class that weighted can hide.

</details>

<details><summary>5. What is data leakage?</summary>

When test data influenced training or tuning (duplicates across splits, tuning on the test set), so test scores are too optimistic and do not predict real performance.

</details>

<details><summary>6. You have no labels for live traffic. How can you still detect drift?</summary>

Monitor proxies: the input distribution (language, length, topics), the predicted-label distribution, and the share of low-confidence predictions, using a measure like PSI; then label a sample to measure real accuracy.

</details>

<details><summary>7. Why mark a known model weakness as <code>xfail(strict=True)</code> instead of deleting the test?</summary>

It keeps the weakness visible in every report, keeps the suite green while the bug is open, and fails as soon as the behaviour is fixed, so the test and the bug record are updated.

</details>

## 10. Interview questions with model answers

<details><summary>1. How do you test a machine-learning classifier?</summary>

With a labelled, versioned golden test set kept separate from training data: per-class precision, recall and F1, a confusion matrix, the metric that matches the business risk as a release gate, slice metrics for fairness, a no-regression comparison with the production model, behaviour tests (invariance, directional), robustness checks (typos, noise), threshold analysis, and drift monitoring after release.

</details>

<details><summary>2. Explain precision and recall to a product manager.</summary>

Precision: when the system raises a flag, how often it is right; low precision means false alarms. Recall: of all the real cases, how many it catches; low recall means misses. We decide which matters more by what a mistake costs: a missed fraud costs money, a false fraud alarm annoys a customer.

</details>

<details><summary>3. How would you test a model for bias?</summary>

Define the groups that matter (language, region, gender, age, device), make sure each has enough labelled examples, compute the same metrics per group, and compare the gaps against an agreed limit. Look at the errors for each group to find the cause, report gaps as defects with impact, and keep slice gates in the regression suite.

</details>

<details><summary>4. What is the difference between data drift and concept drift?</summary>

Data drift: the inputs change (new language mix, new products). Concept drift: the relationship between input and correct output changes (the same question now belongs to a different team, fraud patterns change). Both make past evaluation results stale.

</details>

<details><summary>5. What are train, validation and test splits?</summary>

Training data teaches the model; validation data is used to choose settings and compare versions; test data measures the final model once, honestly. Mixing them, or tuning on the test set, is data leakage and inflates scores.

</details>

<details><summary>6. How do you choose a confidence threshold?</summary>

Plot coverage (how many cases are automated) against precision or accuracy at several thresholds on validation data, then pick the point that meets the business target, for example "95% correct on automated tickets with at least 70% automated", and send the rest to humans. Re-check it when the data drifts.

</details>

## 11. Recap

1. The confusion matrix shows every kind of mistake; precision, recall and F1 come from it.
2. Choose the metric by the cost of each mistake; never trust accuracy alone on imbalanced data.
3. Slice metrics reveal bias that overall numbers hide.
4. Release criteria become pytest gates, including no regression against production.
5. Keep the golden set separate (no leakage), and monitor drift after release.
