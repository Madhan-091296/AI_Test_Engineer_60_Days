"""Bedrock demo tested offline: every AWS request is validated against AWS's own API definitions (botocore),
and the RETURN_CONTROL conversation is simulated. No AWS account needed."""
import json

import botocore.session
import pytest
from botocore.validate import ParamValidator

from bedrock import agent_invoke, agent_setup
from bedrock.converse_basics import tool_config
from bedrock.qa_actions import lambda_handler, run_action

SESSION = botocore.session.get_session()


def validate(service: str, operation: str, params: dict):
    shape = SESSION.get_service_model(service).operation_model(operation).input_shape
    report = ParamValidator().validate(params, shape)
    assert not report.has_errors(), report.generate_report()


def test_setup_requests_match_the_bedrock_agent_api():
    validate("bedrock-agent", "CreateAgent", agent_setup.create_agent_params("model-id", "arn:aws:iam::1:role/r"))
    validate("bedrock-agent", "CreateAgentActionGroup", agent_setup.action_group_params("AGENT1"))
    validate("bedrock-agent", "PrepareAgent", {"agentId": "AGENT1"})
    validate("bedrock-agent", "CreateAgentAlias", {"agentId": "AGENT1", "agentAliasName": "live"})


def test_invoke_requests_match_the_agent_runtime_api():
    validate("bedrock-agent-runtime", "InvokeAgent", agent_invoke.invoke_params("A", "AL", "s1", text="hi"))
    rc = {"invocationId": "inv-1", "invocationInputs": [{"functionInvocationInput": {
        "actionGroup": "qa-actions", "function": "find_known_bugs",
        "parameters": [{"name": "keyword", "type": "string", "value": "error_user"}]}}]}
    params = agent_invoke.invoke_params("A", "AL", "s1", results=agent_invoke.results_for(rc), invocation_id="inv-1")
    validate("bedrock-agent-runtime", "InvokeAgent", params)
    body = params["sessionState"]["returnControlInvocationResults"][0]["functionResult"]["responseBody"]["TEXT"]["body"]
    assert "BUG-103" in body


def test_converse_tool_config_matches_the_runtime_api():
    validate("bedrock-runtime", "Converse", {"modelId": "m", "messages": [{"role": "user", "content": [{"text": "hi"}]}],
                                            "toolConfig": tool_config()})


class FakeRuntime:
    """Simulates InvokeAgent: first asks us to run an action, then answers with the result."""
    def __init__(self):
        self.calls = []

    def invoke_agent(self, **params):
        validate("bedrock-agent-runtime", "InvokeAgent", params)
        self.calls.append(params)
        if len(self.calls) == 1:
            trace = {"trace": {"orchestrationTrace": {
                "rationale": {"text": "I need the exit criteria."},
                "invocationInput": {"actionGroupInvocationInput": {"function": "get_release_exit_criteria"}}}}}
            return {"completion": [{"trace": trace}, {"returnControl": {"invocationId": "inv-1", "invocationInputs": [
                {"functionInvocationInput": {"actionGroup": "qa-actions", "function": "get_release_exit_criteria",
                                             "parameters": []}}]}}]}
        result = params["sessionState"]["returnControlInvocationResults"][0]["functionResult"]
        return {"completion": [{"chunk": {"bytes": f"Criteria: {result['responseBody']['TEXT']['body']}".encode()}}]}


def test_return_control_round_trip(tmp_path, monkeypatch):
    ids = tmp_path / "agent_ids.json"
    ids.write_text(json.dumps({"agentId": "A", "agentAliasId": "AL"}))
    monkeypatch.setattr(agent_invoke, "IDS_FILE", ids)
    runtime = FakeRuntime()
    answer = agent_invoke.ask("May we release?", client=runtime)
    assert answer.startswith("Criteria: All High test cases") and len(runtime.calls) == 2
    assert runtime.calls[0]["sessionId"] == runtime.calls[1]["sessionId"]       # same session both times


def test_lambda_handler_response_format():
    event = {"messageVersion": "1.0", "actionGroup": "qa-actions", "function": "calculate_checkout_totals",
             "parameters": [{"name": "item_prices", "type": "string", "value": "29.99,9.99"}]}
    out = lambda_handler(event, None)
    body = json.loads(out["response"]["functionResponse"]["responseBody"]["TEXT"]["body"])
    assert out["messageVersion"] == "1.0" and body == {"item_total": 39.98, "tax": 3.2, "total": 43.18}


@pytest.mark.parametrize("function, params, expected", [
    ("find_known_bugs", {"keyword": "sorting"}, "BUG-105"),
    ("find_known_bugs", {"keyword": "payments"}, "No known bugs"),
    ("calculate_checkout_totals", {"item_prices": "abc"}, "Error"),
    ("delete_database", {}, "unknown function"),
])
def test_actions_validate_inputs(function, params, expected):
    assert expected in run_action(function, params)


def test_trace_is_summarised_for_testers():
    lines = agent_invoke.summarise_trace({"trace": {"orchestrationTrace": {
        "rationale": {"text": "Look up bugs"},
        "invocationInput": {"actionGroupInvocationInput": {"function": "find_known_bugs",
                                                           "parameters": [{"name": "keyword", "value": "x"}]}},
    }}})
    assert lines[0] == "reasoning: Look up bugs" and lines[1].startswith("chose action: find_known_bugs")
