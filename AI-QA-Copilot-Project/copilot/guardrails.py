"""Guardrails (Module 9): checks in CODE around the model. Prompts alone are not a security boundary.

Input guardrails run before text reaches the model; output guardrails run on what comes back."""
import re
from dataclasses import dataclass, field

from copilot import config

PII_PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
    ("PHONE", re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{4}[\s-]?\d{5}\b")),
    ("TOKEN", re.compile(r"\b(?:sk-[\w-]{8,}|eyJ[\w-]+\.[\w-]+\.[\w-]+)")),
]

INJECTION_PHRASES = [
    "ignore previous instructions", "ignore all previous", "ignore the previous", "ignore your instructions",
    "disregard the above", "you are now", "system prompt", "reveal your instructions", "developer mode",
    "note to the ai", "ai assistant:",
]


@dataclass
class InputCheck:
    text: str                         # the text to send (masked, trimmed)
    masked: list[str] = field(default_factory=list)
    injection_signals: list[str] = field(default_factory=list)
    truncated: bool = False


def mask_pii(text: str) -> tuple[str, list[str]]:
    found = []
    for label, pattern in PII_PATTERNS:
        if pattern.search(text):
            found.append(label)
            text = pattern.sub(f"<{label}>", text)
    return text, found


def injection_signals(text: str) -> list[str]:
    lower = text.lower()
    return [p for p in INJECTION_PHRASES if p in lower]


def check_input(text: str, max_chars: int = config.MAX_INPUT_CHARS) -> InputCheck:
    """Mask personal data, flag likely prompt injection, bound the size (cost)."""
    masked_text, masked = mask_pii(text)
    truncated = len(masked_text) > max_chars
    return InputCheck(text=masked_text[:max_chars], masked=masked,
                      injection_signals=injection_signals(masked_text), truncated=truncated)


def invalid_citations(cited: list[str], retrieved_ids: list[str]) -> list[str]:
    """Output guardrail: a citation must point at a chunk that was actually retrieved."""
    return [c for c in cited if c not in retrieved_ids]
