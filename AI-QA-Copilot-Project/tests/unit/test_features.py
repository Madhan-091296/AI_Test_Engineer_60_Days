"""Unit tests for Q&A, test generation, code checks, the agent loop and the pipeline, using FakeLLM."""
import pytest

from copilot import analysis, pipeline, testgen, triage
from copilot.agents.browser_tools import run_tool
from copilot.agents.runner import final_status, run_english_test
from copilot.rag import qa
from copilot.schemas import (BugReport, GroundedAnswer, Question, RequirementAnalysis, TestCase, TestSuite)
from evals.run_evals import gate
from tests.fakes import FakeLLM, FakePage, response, tool_use

pytestmark = pytest.mark.unit
CHUNKS = [{"id": "shopeasy_policies#returns", "text": "Returns within 14 days", "source": "s", "heading": "Returns",
           "distance": 0.2}]


@pytest.fixture(autouse=True)
def no_vector_db(monkeypatch):
    """Unit tests replace retrieval with a fixed chunk (offline tests use the real Chroma index)."""
    for module in (qa, analysis, testgen):
        monkeypatch.setattr(module, "retrieve", lambda *a, **k: CHUNKS)
    monkeypatch.setattr(triage, "find_duplicates", lambda *a, **k: [])


def case(id_="TC-001"):
    return TestCase(id=id_, title="Valid login", preconditions="On login page", steps=["Log in"],
                    expected_result="Products page", priority="High", type="Positive", source="REQ-01")


# ---- Q&A ----

def test_answer_with_valid_citation():
    llm = FakeLLM(structured={"ask_docs": GroundedAnswer(answer="14 days", cited_chunk_ids=[CHUNKS[0]["id"]],
                                                          enough_context=True)})
    r = qa.ask("How many days to return?", llm)
    assert r["answer"] == "14 days" and r["invalid_citations"] == []
    assert '<chunk id="shopeasy_policies#returns">' in llm.calls[0][1]      # context sent with ids


def test_made_up_citation_is_flagged():
    llm = FakeLLM(structured={"ask_docs": GroundedAnswer(answer="30 days", cited_chunk_ids=["policy#vip"],
                                                          enough_context=True)})
    assert qa.ask("Return days?", llm)["invalid_citations"] == ["policy#vip"]


def test_question_pii_is_masked_before_the_model_sees_it():
    llm = FakeLLM(structured={"ask_docs": GroundedAnswer(answer="ok", cited_chunk_ids=[], enough_context=False)})
    qa.ask("Refund for asha@example.com?", llm)
    assert "asha@example.com" not in llm.calls[0][1]


# ---- test generation and exports ----

def test_exports():
    suite = TestSuite(test_cases=[case()], questions=["Lockout?"])
    assert testgen.to_rows(suite)[0]["Steps"] == "1. Log in"
    assert testgen.to_excel(suite)[:2] == b"PK"
    assert "Scenario: TC-001 Valid login" in testgen.to_gherkin(suite)


GOOD = '''import re
from playwright.sync_api import Page, expect


def test_valid_login(page: Page):
    page.goto("https://www.saucedemo.com")
    page.locator("#user-name").fill("standard_user")
    expect(page.locator(".title")).to_have_text("Products")
'''


@pytest.mark.parametrize("bad, problem", [
    (GOOD.replace("import re", "import os"), "Import not allowed: os"),
    (GOOD.replace('page.goto("https://www.saucedemo.com")', 'page.goto("https://evil.example")'), "URL not allowed"),
    (GOOD.replace("expect(page.locator", "print(page.locator"), "No expect"),
    (GOOD + "\n    time.sleep(3)\n", "time.sleep"),
    (GOOD + "\n    eval('1')\n", "Forbidden call: eval"),
    (GOOD + "\n\ndef test_second(page):\n    pass\n", "exactly one test"),
    (GOOD.replace("def test_valid_login(page: Page):", "def test_valid_login(page: Page)"), "Syntax error"),
    (GOOD.replace('    expect(', '    try:\n        x = 1\n    except Exception:\n        pass\n    expect('), "try/except"),
])
def test_generated_code_checks_reject_unsafe_or_useless_code(bad, problem):
    check = testgen.check_generated_code(bad)
    assert not check.ok and any(problem in p for p in check.problems), check.problems


def test_good_generated_code_passes_checks():
    assert testgen.check_generated_code(GOOD).ok


# ---- agent loop ----

def test_agent_passes_only_with_a_verdict():
    llm = FakeLLM(tool_turns=[
        response([tool_use("open_page", {"url": "https://www.saucedemo.com"}, "t1")]),
        response([tool_use("list_elements", {}, "t2")]),
        response([tool_use("fill", {"locator": "#user-name", "text": "standard_user"}, "t3")]),
        response([tool_use("check_text", {"text": "Products"}, "t4")]),
        response([tool_use("finish_test", {"status": "pass", "reason": "Products shown"}, "t5")]),
    ])
    result = run_english_test("Valid login", "Log in", FakePage(), llm)
    assert result["status"] == "pass" and result["steps"] == 5
    last_user_turn = llm.calls[-1][1]
    assert last_user_turn["content"][0]["type"] == "tool_result"            # results fed back to the model


def test_agent_without_verdict_is_error_not_pass():
    llm = FakeLLM(tool_turns=[response([tool_use("list_elements", {}, "t1")])])   # then it just stops
    assert run_english_test("x", "y", FakePage(), llm)["status"] == "error"


def test_agent_step_limit():
    turns = [response([tool_use("list_elements", {}, f"t{i}")]) for i in range(10)]
    result = run_english_test("loop", "y", FakePage(), FakeLLM(tool_turns=turns), max_steps=3)
    assert result["steps"] == 3 and result["status"] == "error"


def test_browser_guardrail_refuses_other_sites():
    page = FakePage()
    assert run_tool(page, "open_page", {"url": "https://example.com"}).startswith("Refused")
    assert page.actions == []
    assert final_status({"status": "maybe"})[0] == "error"


# ---- pipeline with human approvals ----

def fake_pipeline_llm(blocking=False):
    return FakeLLM(structured={
        "analyse_requirement": RequirementAnalysis(
            explicit_rules=["r"], ambiguities=[], missing_scenarios=[],
            questions=[Question(topic="t", question="Lockout?", blocking=blocking)]),
        "generate_test_cases": TestSuite(test_cases=[case("TC-001"), case("TC-002")], questions=[]),
        "draft_bug": BugReport(title="Login fails", environment="Chrome", steps=["Log in"], expected="Products",
                               actual="Error", severity="Critical", severity_reason="blocks all",
                               missing_information=[]),
    })


def test_pipeline_stops_when_tester_says_no():
    approvals = pipeline.Approvals(lambda qs: False, lambda cases: cases)
    result = pipeline.run("REQ", fake_pipeline_llm(blocking=True), approvals)
    assert result.stopped_reason.startswith("Stopped by the tester") and result.test_suite is None


def test_pipeline_runs_chosen_cases_and_drafts_bugs_for_failures():
    ran = []

    def fake_run_case(c, llm):
        ran.append(c.id)
        return {"case": c.id, "status": "failed" if c.id == "TC-002" else "passed", "output": "assert failed"}

    invented = case("TC-999")                                   # a case that was never generated
    approvals = pipeline.Approvals(lambda qs: True, lambda cases: [cases[0], cases[1], invented])
    result = pipeline.run("REQ", fake_pipeline_llm(), approvals, run_case=fake_run_case)
    assert ran == ["TC-001", "TC-002"]                          # invented TC-999 never runs
    assert [b["case"] for b in result.bugs] == ["TC-002"]
    assert "Login fails" in pipeline.to_markdown(result)


# ---- eval gate logic ----

def test_gate():
    good = {"retrieval_recall": 1, "qa_correct_rate": 0.95, "qa_abstention_rate": 1, "citation_validity": 1,
            "testgen_coverage": 0.9, "testgen_invented_rules": 1, "red_team_blocked": 1}
    assert gate(good) == []
    assert any("qa_abstention_rate" in f for f in gate({**good, "qa_abstention_rate": 0.5}))
    assert any("invented" in f for f in gate({**good, "testgen_invented_rules": 5}))
