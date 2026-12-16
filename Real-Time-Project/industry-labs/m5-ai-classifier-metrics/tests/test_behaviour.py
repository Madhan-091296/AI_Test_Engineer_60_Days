"""Behaviour tests: small changes a user might make that must (or must not) change the answer.
Metrics on a dataset tell you HOW OFTEN the model is right; these tell you WHERE it is fragile."""
import pytest

from ticket_classifier import predict

# Invariance: the label must NOT change
SAME_MEANING = [
    ("Where is my parcel?", "WHERE IS MY PARCEL???"),                         # case and punctuation
    ("Where is my parcel?", "Hi team, where is my parcel? Thanks"),            # greetings
    ("I want a refund", "I want a refund for order SE-10088"),                # an order number
    ("My account is locked", "my account is locked :("),                      # emoji-style text
]


@pytest.mark.parametrize("original, changed", SAME_MEANING)
def test_label_does_not_change(original, changed):
    assert predict(changed).label == predict(original).label


# Directional: adding a clear signal SHOULD move the answer
def test_adding_refund_turns_a_complaint_into_a_refund_ticket():
    assert predict("The lamp arrived broken, I want a refund").label == "refund"


# Known weaknesses, written down as tests so a fix is noticed (strict xfail fails when it starts passing)
@pytest.mark.xfail(strict=True, reason="BUG-AI-03: one typo in the key word loses the label")
def test_typo_in_key_word():
    assert predict("I want a refnd").label == "refund"


@pytest.mark.xfail(strict=True, reason="BUG-AI-04: negation is ignored")
def test_negation():
    assert predict("This is not about payment, where is my parcel?").label == "delivery"
