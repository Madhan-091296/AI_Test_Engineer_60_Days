"""Day 31: testing the tools an agent calls. Fully offline: no model, no AWS.

What a tool test suite covers (the same list as the notes):
  contract      invalid input is rejected with field-level messages, never an exception
  behaviour     filters, limits, truncation, hints
  safety        preview before change, idempotency, refuses the wrong targets, a host approval gate
  robustness    a failing tool returns an error result; output stays under the cap and valid JSON
  adapters      Claude, Bedrock, LangChain and MCP all expose the same contract
  descriptions  linted, because the model reads them to choose a tool
"""
import asyncio
import json
from types import SimpleNamespace

import botocore.session
import pytest
from botocore.validate import ParamValidator

from tool_dev import adapters, qa_tools
from tool_dev.qa_tools import TOOLS, run_tool, to_text

BUG = {"test_id": "TC-022", "title": "Finish does not complete the order for error_user",
       "steps": ["Log in as error_user", "Add an item", "Check out", "Click Finish"],
       "expected": "Thank-you page is shown", "actual": "Nothing happens", "severity": "Critical"}


@pytest.fixture(autouse=True)
def fresh_store(monkeypatch):
    store = qa_tools.BugStore()
    monkeypatch.setattr(qa_tools, "STORE", store)
    return store


# ---------------------------------------------------------------- contract
@pytest.mark.parametrize("args, field", [
    ({"status": "broken"}, "status"),
    ({"limit": 0}, "limit"),
    ({"limit": 500}, "limit"),
    ({"suite": "x" * 51}, "suite"),
    ({"unexpected": 1}, "unexpected"),
])
def test_invalid_search_input_is_rejected_with_the_field_named(args, field):
    result = run_tool("search_test_results", args)
    assert result["ok"] is False
    assert field in [d["field"] for d in result["details"]]


@pytest.mark.parametrize("change, field", [
    ({"test_id": "22"}, "test_id"),
    ({"title": "Broken"}, "title"),
    ({"steps": []}, "steps"),
    ({"steps": ["step"] * 16}, "steps"),
    ({"severity": "Blocker"}, "severity"),
])
def test_invalid_bug_input_is_rejected(change, field):
    result = run_tool("create_bug_draft", {**BUG, **change})
    assert result["ok"] is False and field in [d["field"] for d in result["details"]]


def test_unknown_tool_lists_the_available_ones():
    result = run_tool("delete_everything", {})
    assert result["ok"] is False and "search_test_results" in result["error"]


def test_results_carry_the_tool_version():
    assert run_tool("search_test_results", {})["tool_version"] == qa_tools.TOOL_VERSION


# ---------------------------------------------------------------- behaviour
def test_filters_combine():
    result = run_tool("search_test_results", {"status": "failed", "suite": "checkout"})
    assert {r["test_id"] for r in result["results"]} == {"TC-020", "TC-022"}


def test_text_search_is_case_insensitive_over_name_and_error():
    result = run_tool("search_test_results", {"text": "TIMEOUTERROR"})
    assert [r["test_id"] for r in result["results"]] == ["TC-011"]


def test_limit_sets_truncated_and_a_hint():
    result = run_tool("search_test_results", {"limit": 2})
    assert result["returned"] == 2 and result["total"] == 12 and result["truncated"] is True
    assert "Raise limit" in result["hint"]


def test_no_match_gives_a_hint_the_model_can_use():
    result = run_tool("search_test_results", {"suite": "payments"})
    assert result["total"] == 0 and "Known suites" in result["hint"] and "checkout" in result["hint"]


def test_long_error_text_is_trimmed(monkeypatch):
    rows = qa_tools.load_results()
    rows[0]["error"] = "Traceback " * 100
    monkeypatch.setattr(qa_tools, "load_results", lambda: rows)
    result = run_tool("search_test_results", {"suite": "login", "limit": 1})
    assert len(result["results"][0]["error"]) <= 120      # the documented contract, not the constant


# ---------------------------------------------------------------- safety
def test_without_confirm_it_only_previews(fresh_store):
    result = run_tool("create_bug_draft", BUG)
    assert result["needs_confirmation"] is True and result["preview"]["test_id"] == "TC-022"
    assert fresh_store.bugs == {}


def test_confirm_creates_once_and_repeating_is_idempotent(fresh_store):
    first = run_tool("create_bug_draft", {**BUG, "confirm": True})
    second = run_tool("create_bug_draft", {**BUG, "confirm": True, "title": "Same failure, reworded title"})
    assert first["created"] is True and second["created"] is False
    assert first["bug_id"] == second["bug_id"] and len(fresh_store.bugs) == 1


@pytest.mark.parametrize("test_id, reason", [("TC-001", "passed"), ("TC-023", "skipped"), ("TC-999", "Unknown")])
def test_refuses_bugs_for_passed_skipped_or_unknown_tests(test_id, reason, fresh_store):
    result = run_tool("create_bug_draft", {**BUG, "test_id": test_id, "confirm": True})
    assert result["ok"] is False and reason in result["error"] and fresh_store.bugs == {}


def test_host_approval_gate_blocks_a_confirmed_call_the_human_rejects(monkeypatch, fresh_store):
    """The model asks to create the bug with confirm=true; the human says no; nothing is created."""
    from tool_dev import demo_agent
    tool_call = SimpleNamespace(type="tool_use", id="t1", name="create_bug_draft", input={**BUG, "confirm": True})
    replies = iter([SimpleNamespace(content=[tool_call]),
                    SimpleNamespace(content=[SimpleNamespace(type="text", text="Understood, not created.")])])
    seen = []

    class FakeMessages:
        def create(self, **kwargs):
            seen.append(kwargs["messages"][-1])
            return next(replies)

    monkeypatch.setattr(demo_agent, "client", lambda: SimpleNamespace(messages=FakeMessages()))
    monkeypatch.setattr("builtins.input", lambda prompt: "n")
    assert demo_agent.run("Create the bug") == "Understood, not created."
    assert fresh_store.bugs == {}
    tool_result = seen[-1]["content"][0]
    assert tool_result["is_error"] is True and "declined" in tool_result["content"]


# ---------------------------------------------------------------- robustness
def test_a_crashing_tool_returns_an_error_instead_of_raising(monkeypatch):
    def broken():
        raise OSError("disk gone")
    monkeypatch.setattr(qa_tools, "load_results", broken)
    result = run_tool("search_test_results", {})
    assert result == {"ok": False, "error": "Tool failed: OSError. Try again later or report it."}


def test_output_cap_keeps_valid_json():
    text = to_text({"ok": True, "results": ["x" * 100] * 200})
    assert len(text) <= qa_tools.MAX_OUTPUT_CHARS
    assert json.loads(text)["truncated"] is True


# ---------------------------------------------------------------- adapters share one contract
def _mcp_tools():
    return {t.name: t for t in asyncio.run(adapters.build_mcp_server().list_tools())}


def test_every_adapter_exposes_the_same_tools_fields_and_required_fields():
    mcp_tools = _mcp_tools()
    lc_tools = {t.name: t for t in adapters.langchain_tools()}
    bedrock = {f["name"]: f for f in adapters.bedrock_functions()}
    for name, spec in TOOLS.items():
        schema = spec.input_model.model_json_schema()
        fields, required = set(schema["properties"]), set(schema.get("required", []))
        claude = next(t for t in adapters.anthropic_tools() if t["name"] == name)["input_schema"]
        assert set(claude["properties"]) == fields and set(claude.get("required", [])) == required
        assert set(mcp_tools[name].input_schema["properties"]) == fields
        assert set(mcp_tools[name].input_schema.get("required", [])) == required
        assert set(lc_tools[name].args) == fields
        params = bedrock[name]["parameters"]
        assert set(params) == fields and {k for k, v in params.items() if v["required"]} == required


def test_mcp_keeps_the_constraints_and_annotations():
    tools = _mcp_tools()
    props = tools["search_test_results"].input_schema["properties"]
    assert props["limit"]["maximum"] == 50 and props["limit"]["minimum"] == 1
    assert tools["search_test_results"].annotations.read_only_hint is True
    assert tools["create_bug_draft"].annotations.read_only_hint is False


def test_mcp_reports_a_refusal_as_a_tool_error():
    from mcp.server.mcpserver.exceptions import ToolError
    server = adapters.build_mcp_server()
    with pytest.raises(ToolError, match="Bugs are only drafted for failed or flaky tests"):
        asyncio.run(server.call_tool("create_bug_draft", {**BUG, "test_id": "TC-001"}))


def test_langchain_invalid_input_comes_back_as_text():
    search = next(t for t in adapters.langchain_tools() if t.name == "search_test_results")
    result = json.loads(search.invoke({"limit": 500}))
    assert result["ok"] is False and result["details"][0]["field"] == "limit"


def test_bedrock_function_schema_is_valid_for_create_agent_action_group():
    model = botocore.session.get_session().get_service_model("bedrock-agent")
    request = {"agentId": "ABCDEFGHIJ", "agentVersion": "DRAFT", "actionGroupName": "qa-tools",
               "actionGroupExecutor": {"customControl": "RETURN_CONTROL"},
               "functionSchema": {"functions": adapters.bedrock_functions()}}
    report = ParamValidator().validate(request, model.operation_model("CreateAgentActionGroup").input_shape)
    assert not report.has_errors(), report.generate_report()


def test_bedrock_string_values_are_coerced():
    params = [{"name": "test_id", "type": "string", "value": "TC-020"},
              {"name": "title", "type": "string", "value": "Last name is cleared on checkout step one"},
              {"name": "steps", "type": "array", "value": '["Open checkout", "Type Smith"]'},
              {"name": "expected", "type": "string", "value": "Text stays"},
              {"name": "actual", "type": "string", "value": "Text is cleared"},
              {"name": "severity", "type": "string", "value": "Major"},
              {"name": "confirm", "type": "boolean", "value": "false"}]
    result = run_tool("create_bug_draft", adapters.from_bedrock(params))
    assert result["needs_confirmation"] is True and result["preview"]["steps"] == ["Open checkout", "Type Smith"]
    assert run_tool("search_test_results", adapters.from_bedrock(
        [{"name": "limit", "type": "integer", "value": "3"}]))["returned"] == 3


# ---------------------------------------------------------------- descriptions are part of the product
@pytest.mark.parametrize("spec", TOOLS.values(), ids=list(TOOLS))
def test_descriptions_are_specific_enough_for_a_model(spec):
    assert 100 <= len(spec.description) <= 1000, "say what it does, when to use it, what it returns"
    assert "Read-only" in spec.description if spec.read_only else "confirm" in spec.description
    for name, field in spec.input_model.model_fields.items():
        assert field.description and len(field.description) >= 10, f"{spec.name}.{name} needs a description"
