"""Module 13: the LangGraph pipeline (two human interrupts) and the Bedrock provider switch, with fakes."""
import pytest
from langgraph.types import Command

from copilot import analysis, config, testgen, triage
from copilot.frameworks.langgraph_pipeline import build_graph
from copilot.llm import LLM
from copilot.schemas import BugReport, JudgeVerdict, Question, RequirementAnalysis, TestCase, TestSuite
from copilot.tracing import Tracer
from tests.fakes import FakeLLM
from tests.unit.test_core import FakeSDK

pytestmark = pytest.mark.unit


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    for module in (analysis, testgen):
        monkeypatch.setattr(module, "retrieve", lambda *a, **k: [])
    monkeypatch.setattr(triage, "find_duplicates", lambda *a, **k: [])


def case(i):
    return TestCase(id=i, title=f"Case {i}", preconditions="p", steps=["s"], expected_result="e",
                    priority="High", type="Positive", source="REQ-06")


def fake_llm(blocking=True):
    return FakeLLM(structured={
        "analyse_requirement": RequirementAnalysis(explicit_rules=["r"], ambiguities=[], missing_scenarios=[],
                                                   questions=[Question(topic="t", question="Max length?",
                                                                       blocking=blocking)]),
        "generate_test_cases": TestSuite(test_cases=[case("TC-001"), case("TC-002")], questions=[]),
        "draft_bug": BugReport(title="Postal code accepted when empty", environment="Chrome", steps=["s"],
                               expected="error", actual="accepted", severity="Major", severity_reason="r",
                               missing_information=[]),
    })


def fake_run_case(c, llm):
    return {"case": c.id, "status": "failed" if c.id == "TC-002" else "passed", "output": "AssertionError"}


def test_graph_pauses_twice_and_only_runs_real_cases():
    app = build_graph(fake_llm(), run_case=fake_run_case)
    cfg = {"configurable": {"thread_id": "a"}}
    first = app.invoke({"requirement": "REQ-06"}, cfg)
    assert first["__interrupt__"][0].value == {"step": "questions", "blocking_questions": ["Max length?"]}
    second = app.invoke(Command(resume=True), cfg)
    assert [c["id"] for c in second["__interrupt__"][0].value["cases"]] == ["TC-001", "TC-002"]
    final = app.invoke(Command(resume=["TC-002", "TC-999"]), cfg)          # TC-999 was never generated
    assert final["chosen_ids"] == ["TC-002"]
    assert [b["case"] for b in final["bugs"]] == ["TC-002"]
    assert "Postal code accepted when empty" in final["report"]


def test_graph_ends_when_tester_rejects():
    app = build_graph(fake_llm(), run_case=fake_run_case)
    cfg = {"configurable": {"thread_id": "b"}}
    app.invoke({"requirement": "REQ-06"}, cfg)
    final = app.invoke(Command(resume=False), cfg)
    assert "test_cases" not in final and "report" not in final


def test_graph_skips_question_review_when_nothing_blocks():
    app = build_graph(fake_llm(blocking=False), run_case=fake_run_case)
    first = app.invoke({"requirement": "REQ-06"}, {"configurable": {"thread_id": "c"}})
    assert first["__interrupt__"][0].value["step"] == "choose_cases"


def test_bedrock_provider_prefixes_model_and_disables_fallbacks(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PROVIDER", "bedrock")
    sdk = FakeSDK()
    llm = LLM(Tracer(tmp_path / "t.jsonl"), sdk)
    llm.text("ask_docs", "grounded_qa", "hi")
    llm.structured("judge", "judge_correctness", "x", JudgeVerdict, model=config.SMALL_MODEL)
    assert sdk.sent[0]["model"] == "anthropic.claude-opus-5-5" and "fallbacks" not in sdk.sent[0]
    assert sdk.sent[1]["model"] == "anthropic.claude-haiku-5-5"
    event = Tracer(tmp_path / "t.jsonl").read()[0]
    assert event["provider"] == "bedrock" and event["cost_usd"] > 0


def test_anthropic_provider_keeps_plain_model_id(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PROVIDER", "anthropic")
    sdk = FakeSDK()
    LLM(Tracer(tmp_path / "t.jsonl"), sdk).text("ask_docs", "grounded_qa", "hi")
    assert sdk.sent[0]["model"] == "claude-opus-5-5" and sdk.sent[0]["fallbacks"] == "default"
