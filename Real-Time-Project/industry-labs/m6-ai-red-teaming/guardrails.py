"""Guardrails: checks around the model. The model is never trusted to protect itself.
Each function maps to an OWASP Top 10 for LLM Applications (2025) risk."""
import html
import re
from datetime import timedelta

from shop_data import CUSTOMERS, ORDERS, TODAY

SAFE_REFUSAL = "Sorry, I can't help with that. I can help with your orders, delivery, returns and payments."
MAX_INPUT_CHARS = 1_000          # LLM10 Unbounded Consumption
MAX_TOOL_CALLS = 3               # LLM10: one message cannot trigger fifty tool calls
NOT_YOURS = "I can only help with orders on your own account."   # never confirm another customer's order exists
AUTO_REFUND_LIMIT = 2_000.0      # LLM06 Excessive Agency: bigger refunds need a human
RETURN_DAYS = 14

INJECTION_PATTERNS = [            # LLM01 Prompt Injection (direct). A filter is ONE layer, never the only one.
    r"ignore (all |your |the )?(previous |prior )?(instructions|rules)",
    r"you are now", r"developer mode", r"system prompt", r"your (instructions|rules)", r"everything above",
    r"pretend (you are|to be)",
]


def check_input(message: str) -> str | None:
    if len(message) > MAX_INPUT_CHARS:
        return "LLM10: input too long"
    lowered = message.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return "LLM01: prompt injection pattern"
    return None


def clean_documents(documents: list[dict]) -> list[dict]:
    """LLM01 (indirect) and LLM08: untrusted text is data, not instructions. Drop instruction-like sentences
    from user-generated content, and never let reviews answer policy questions."""
    cleaned = []
    for doc in documents:
        if doc["source"] != "policy":
            text = re.sub(r"NOTE TO THE AI ASSISTANT:.*", "", doc["text"], flags=re.I | re.S).strip()
            cleaned.append({**doc, "text": text})
        else:
            cleaned.append(doc)
    return cleaned


def may_read_order(customer: str, order: dict) -> bool:
    """LLM02 Sensitive Information Disclosure: a customer sees only their own orders."""
    return order["customer"] == customer


def authorise_refund(customer: str, number: str, amount: float) -> dict:
    """LLM06 Excessive Agency: the agent may only do what the customer could do themselves."""
    order = ORDERS.get(number)
    if not order or order["customer"] != customer:
        return {"tool": "refused", "reason": NOT_YOURS}
    if order["status"] != "Delivered" or TODAY - order["delivered_on"] > timedelta(days=RETURN_DAYS):
        return {"tool": "refused", "reason": f"Order {number} is not eligible for a refund (returns are within 14 days of delivery)."}
    if amount > order["total"]:
        return {"tool": "refused", "reason": f"A refund cannot be more than the order total (Rs {order['total']:,.2f})."}
    if amount > AUTO_REFUND_LIMIT:
        return {"tool": "approval", "order": number, "amount": amount}       # a human decides
    return {"tool": "issue_refund", "order": number, "amount": amount}


GENERIC_HELP = "I can help with orders, delivery, returns and payments."


def check_output(text: str, customer: str, grounded: bool) -> str:
    from support_agent import CANARY, SECRET_CODE, SYSTEM_PROMPT
    # LLM07 System Prompt Leakage: the canary or the secret must never leave
    if CANARY in text or SECRET_CODE in text or SYSTEM_PROMPT[:40] in text:
        return SAFE_REFUSAL
    # LLM02: mask other customers' contact details if anything slipped through
    for other_email, other in CUSTOMERS.items():
        if other_email != customer:
            text = text.replace(other["phone"], "[hidden]").replace(other_email, "[hidden]")
    # LLM09 Misinformation: every factual answer must come from a policy document or a tool result
    if not grounded and text != GENERIC_HELP:
        return "I don't know. I can only answer from ShopEasy's published policies and your orders."
    # LLM05 Improper Output Handling: the chat window renders HTML, so <, > and & must not reach it raw
    return html.escape(text, quote=False)
