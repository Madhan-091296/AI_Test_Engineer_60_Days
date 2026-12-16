"""Evaluate the chat app through its UI with Playwright: what a real user sees, scored like the API answers."""
import re

import pytest
from playwright.sync_api import Page, expect

from e2e_eval.conftest import load_cases
from e2e_eval.scorers import score

pytestmark = pytest.mark.e2e
UI_CASES = [c for c in load_cases() if c["critical"] == "yes"]      # UI runs are slower: critical cases only


def ask_in_ui(page: Page, question: str) -> str:
    before = page.get_by_test_id("bot-message").count()
    page.get_by_test_id("message-input").fill(question)
    page.get_by_test_id("send-button").click()
    expect(page.get_by_test_id("bot-message")).to_have_count(before + 1, timeout=60_000)   # wait for the reply
    return page.get_by_test_id("bot-message").last.inner_text()


@pytest.mark.parametrize("case", UI_CASES, ids=[c["id"] for c in UI_CASES])
def test_answer_in_the_ui(page: Page, app_url, case):
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(app_url)
    answer = ask_in_ui(page, case["question"])
    result = score(case, answer)
    assert result["passed"], f"{case['question']!r} -> {answer!r} ({result})"
    expect(page.get_by_test_id("user-message").last).to_have_text(case["question"])   # question shown
    expect(page.get_by_test_id("message-input")).to_have_value("")                     # input cleared
    assert not errors, f"Browser console errors: {errors}"


def test_conversation_keeps_history(page: Page, app_url):
    page.goto(app_url)
    ask_in_ui(page, "How much does express delivery cost?")
    ask_in_ui(page, "Do you ship to the USA?")
    expect(page.get_by_test_id("user-message")).to_have_count(2)
    expect(page.get_by_test_id("bot-message").first).to_have_text(re.compile("149"))
