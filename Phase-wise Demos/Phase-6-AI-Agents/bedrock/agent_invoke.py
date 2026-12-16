"""Day 36: talk to the Bedrock Agent. When it wants an action, Bedrock RETURNS CONTROL to us:
we run the function locally (qa_actions.run_action) and send the result back in sessionState.

Run:  python -m bedrock.agent_invoke "Are there Critical bugs for error_user? Can we release?"
"""
import json
import os
import sys
import uuid

from bedrock.agent_setup import IDS_FILE
from bedrock.qa_actions import run_action, to_params


def runtime_client():
    import boto3
    return boto3.client("bedrock-agent-runtime", region_name=os.getenv("AWS_REGION", "us-east-1"))


def invoke_params(agent_id: str, alias_id: str, session_id: str, text: str | None = None,
                  results: list | None = None, invocation_id: str | None = None) -> dict:
    params = {"agentId": agent_id, "agentAliasId": alias_id, "sessionId": session_id, "enableTrace": True}
    if results is not None:      # second call: hand the action results back to the agent
        params["sessionState"] = {"invocationId": invocation_id, "returnControlInvocationResults": results}
    else:
        params["inputText"] = text
    return params


def summarise_trace(trace_event: dict) -> list[str]:
    """Turn one trace event into readable lines: the agent's reasoning, the actions it chose, what it observed."""
    trace = trace_event.get("trace", {})
    lines = []
    orch = trace.get("orchestrationTrace", {})
    if "rationale" in orch:
        lines.append(f"reasoning: {orch['rationale'].get('text', '')[:150]}")
    action = orch.get("invocationInput", {}).get("actionGroupInvocationInput")
    if action:
        lines.append(f"chose action: {action.get('function')} {action.get('parameters', [])}")
    if "observation" in orch:
        lines.append(f"observation: {orch['observation'].get('type')}")
    if "guardrailTrace" in trace:
        lines.append(f"guardrail: {trace['guardrailTrace'].get('action')}")
    if "failureTrace" in trace:
        lines.append(f"FAILURE: {trace['failureTrace'].get('failureReason')}")
    return lines


def read_stream(completion) -> tuple[str, dict | None, list[str]]:
    """The response is an event stream: text chunks, trace events, or a returnControl request."""
    text, return_control, trace_lines = "", None, []
    for event in completion:
        if "chunk" in event:
            text += event["chunk"]["bytes"].decode("utf-8")
        elif "returnControl" in event:
            return_control = event["returnControl"]
        elif "trace" in event:
            trace_lines += summarise_trace(event["trace"])
    return text, return_control, trace_lines


def results_for(return_control: dict) -> list[dict]:
    """Run each requested function locally and package the results the way InvokeAgent expects."""
    results = []
    for item in return_control["invocationInputs"]:
        call = item["functionInvocationInput"]
        output = run_action(call["function"], to_params(call.get("parameters")))
        print(f"   [local action] {call['function']}({to_params(call.get('parameters'))}) -> {output[:80]}")
        results.append({"functionResult": {"actionGroup": call["actionGroup"], "function": call["function"],
                                           "responseBody": {"TEXT": {"body": output}}}})
    return results


def ask(question: str, client=None, max_rounds: int = 5) -> str:
    ids = json.loads(IDS_FILE.read_text(encoding="utf-8"))
    client = client or runtime_client()
    session = str(uuid.uuid4())             # same session id = the agent remembers the conversation
    response = client.invoke_agent(**invoke_params(ids["agentId"], ids["agentAliasId"], session, text=question))
    for _ in range(max_rounds):
        text, return_control, trace_lines = read_stream(response["completion"])
        for line in trace_lines:
            print(f"   [trace] {line}")
        if not return_control:
            return text
        response = client.invoke_agent(**invoke_params(ids["agentId"], ids["agentAliasId"], session,
                                                       results=results_for(return_control),
                                                       invocation_id=return_control["invocationId"]))
    return "Stopped: too many action rounds."


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Are there Critical bugs for error_user, and may we release? Total for 29.99 and 9.99?"
    print("\nAgent:", ask(q))
