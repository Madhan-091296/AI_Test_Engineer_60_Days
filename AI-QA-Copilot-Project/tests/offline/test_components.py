"""Real components, no LLM calls: vector search, duplicate detection, running generated tests, MCP tools."""
import asyncio
import json

import pytest

from copilot import testgen, triage
from copilot.rag.index import build_index, retrieve
from copilot.schemas import GeneratedTest
from evals.metrics import load, retrieval_recall

pytestmark = pytest.mark.offline


@pytest.fixture(scope="module", autouse=True)
def index():
    assert build_index() >= 20


def test_retrieval_recall_meets_the_gate():
    recall, misses = retrieval_recall(load("rag_qa.csv"))
    print(f"retrieval recall@4 = {recall:.2f}, misses: {misses}")
    assert recall >= 0.90, misses


def test_retrieval_returns_ids_and_distances():
    top = retrieve("How much is express delivery?", k=2)[0]
    assert top["id"] == "shopeasy_policies#shipping" and 0 <= top["distance"] < 1


def test_reworded_bug_is_found_as_duplicate():
    hits = triage.find_duplicates("Cannot type surname at checkout as problem_user",
                                  "The last name box stays empty so Continue shows Last Name is required")
    assert hits[0]["id"] == "BUG-102" and hits[0]["likely_duplicate"], hits


def test_unrelated_bug_is_not_a_duplicate():
    hits = triage.find_duplicates("Monthly invoice PDF has the wrong company logo", "")
    assert not any(h["likely_duplicate"] for h in hits), hits


GENERATED = '''import re
from playwright.sync_api import Page, expect


def test_locked_out_user_sees_error(page: Page):
    page.goto("https://www.saucedemo.com")
    page.locator("#user-name").fill("locked_out_user")
    page.locator("#password").fill("secret_sauce")
    page.locator("#login-button").click()
    expect(page.locator("[data-test='error']")).to_contain_text("{expected}")
'''


def test_generated_test_is_checked_then_run_for_real():
    generated = GeneratedTest(filename_slug="offline_locked_out_check",
                              code=GENERATED.format(expected="Sorry, this user has been locked out."))
    assert testgen.check_generated_code(generated.code).ok
    run = testgen.run_generated_test(generated)
    assert run.passed, run.output


def test_generated_test_with_wrong_expectation_fails_for_real():
    generated = GeneratedTest(filename_slug="offline_wrong_expectation",
                              code=GENERATED.format(expected="Welcome back"))
    run = testgen.run_generated_test(generated, timeout=60)
    assert not run.passed


def test_mcp_server_exposes_tools_and_free_tools_work():
    from copilot import mcp_server
    names = {t.name for t in asyncio.run(mcp_server.mcp.list_tools())}
    assert {"search_docs", "ask_docs", "analyse_requirement", "generate_test_cases",
            "find_duplicate_bugs", "usage_summary"} <= names
    assert json.loads(mcp_server.search_docs("postal code required"))[0]["id"].startswith("saucedemo_requirements#")
    assert json.loads(mcp_server.find_duplicate_bugs("Finish button does nothing for error_user"))[0]["id"] == "BUG-103"
