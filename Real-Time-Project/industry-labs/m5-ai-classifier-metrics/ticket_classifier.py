"""ShopEasy's support-ticket router: sends each customer message to the right team.

This stands in for an AI model (an ML classifier or an LLM prompt). It is deliberately simple and
offline, so the whole class gets the same results without an API key. What you learn here, measuring
a classifier with a golden dataset, is the same for any model: you only change predict().

    from ticket_classifier import predict
    predict("Where is my order?")        # Prediction(label='delivery', confidence=0.83)
"""
import math
import re
from dataclasses import dataclass

LABELS = ["refund", "delivery", "payment", "account", "other"]

# word -> weight, per team. A real model learns these from past tickets; this one was built from English
# tickets only, before Hinglish messages became common. That gap is what the evaluation should find.
KEYWORDS = {
    "refund":   {"refund": 3, "return": 2, "returned": 2, "money back": 3, "send back": 2,
                 "damaged": 1, "broken": 1},
    "delivery": {"delivery": 2, "deliver": 2, "delivered": 2, "order": 1, "parcel": 2, "courier": 2,
                 "track": 3, "shipping": 2, "late": 2, "reach": 1},
    "payment":  {"payment": 3, "pay": 2, "upi": 2, "card": 2, "charged": 2, "debited": 2, "declined": 2,
                 "cash on delivery": 3, "cod": 3, "net banking": 3, "deducted": 2},
    "account":  {"account": 3, "password": 3, "log in": 3, "login": 3, "email": 2, "profile": 2,
                 "locked": 2, "lock": 2},
}


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float          # 0 to 1: how sure the model is


def scores(text: str) -> dict[str, float]:
    t = " " + re.sub(r"[^a-z0-9 ]", " ", text.lower()) + " "
    return {label: float(sum(w for word, w in words.items() if f" {word} " in t))
            for label, words in KEYWORDS.items()}


def predict(text: str) -> Prediction:
    s = scores(text)
    if max(s.values()) == 0:
        return Prediction("other", 0.40)            # nothing recognised: "other", and not sure about it
    exp = {k: math.exp(v) for k, v in s.items()}    # softmax: turn scores into probabilities
    best = max(exp, key=exp.get)
    return Prediction(best, round(exp[best] / sum(exp.values()), 2))
