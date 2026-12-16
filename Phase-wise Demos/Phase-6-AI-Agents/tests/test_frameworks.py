"""LangChain and LangGraph demos tested offline with LangChain's fake chat models (no API key)."""
import json

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.types import Command

from frameworks.langchain_basics import (PolicyRetriever, find_known_bug, rag_chain, scenario_chain,
                                         cases_chain_with_parser)
from frameworks.langgraph_pipeline import build_graph

ANALYSIS_BLOCKING = json.dumps({"ambiguities": ["'some coupons'"], "blocking_questions": ["Which coupons expire?"]})
ANALYSIS_CLEAR = json.dumps({"ambiguities": [], "blocking_questions": []})
CASES = json.dumps({"cases": [{"id": "TC-1", "title": "Valid coupon", "expected_result": "Discount applied",
                               "type": "Positive"}], "questions": []})


def test_lcel_chain_fills_the_prompt_and_parses_text():
    model = FakeListChatModel(responses=["Verify a valid login"])
    assert scenario_chain(model).invoke({"count": 1, "requirement": "Login"}) == "Verify a valid login"


def test_pydantic_parser_turns_json_text_into_objects():
    result = cases_chain_with_parser(FakeListChatModel(responses=[CASES])).invoke(
        {"count": 1, "requirement": "Coupons"})
    assert result.cases[0].id == "TC-1"


def test_retriever_finds_the_right_policy():
    docs = PolicyRetriever(k=1).invoke("Can I pay cash on delivery?")
    assert docs[0].metadata["id"] == "payments"


def test_rag_chain_puts_retrieved_context_in_the_prompt():
    class Recording(FakeListChatModel):
        seen: list = []

        def _call(self, messages, *args, **kwargs):
            self.seen.append(messages[-1].content)
            return super()._call(messages, *args, **kwargs)

    model = Recording(responses=["COD only under Rs 5,000 [payments]"])
    assert "[payments]" in rag_chain(model).invoke("Cash on delivery for Rs 6,000?")
    assert "[payments] UPI, cards" in model.seen[0]


def test_tool_is_a_plain_function_with_a_schema():
    assert "BUG-103" in find_known_bug.invoke({"keyword": "error_user"})
    assert find_known_bug.name == "find_known_bug" and "keyword" in find_known_bug.args


def test_graph_pauses_for_a_human_and_resumes_when_approved():
    app = build_graph(FakeListChatModel(responses=[ANALYSIS_BLOCKING, CASES]))
    config = {"configurable": {"thread_id": "t1"}}
    paused = app.invoke({"requirement": "Coupons"}, config)
    assert paused["__interrupt__"][0].value["blocking_questions"] == ["Which coupons expire?"]
    final = app.invoke(Command(resume=True), config)
    assert "TC-1" in final["report"] and "Which coupons expire?" in final["report"]


def test_graph_stops_when_the_human_rejects():
    app = build_graph(FakeListChatModel(responses=[ANALYSIS_BLOCKING, CASES]))
    config = {"configurable": {"thread_id": "t2"}}
    app.invoke({"requirement": "Coupons"}, config)
    final = app.invoke(Command(resume=False), config)
    assert "report" not in final and final["approved"] is False


def test_graph_skips_review_when_nothing_blocks():
    app = build_graph(FakeListChatModel(responses=[ANALYSIS_CLEAR, CASES]))
    final = app.invoke({"requirement": "Login"}, {"configurable": {"thread_id": "t3"}})
    assert "__interrupt__" not in final and "TC-1" in final["report"]
