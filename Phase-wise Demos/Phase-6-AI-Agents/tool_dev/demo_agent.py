"""Day 31: Claude uses the two tools to triage a test run, with a human approval gate in YOUR code.

    python -m tool_dev.demo_agent
    python -m tool_dev.demo_agent "Which checkout tests failed? Draft a bug for the most serious one."

Note the design: the model sets confirm=true when it believes the user approved, but the host program
still asks the human before any state-changing call runs. Never let the model be the only gate.
"""
import json
import sys

from common.llm import MODEL, client, text_of
from tool_dev.adapters import anthropic_tools
from tool_dev.qa_tools import TOOLS, run_tool, to_text

MAX_STEPS = 8
SYSTEM = ("You are a QA triage assistant. Use the tools to answer from the real test results only. "
          "Before creating a bug, show the preview and ask the user to approve it.")


def approved_by_human(name: str, args: dict) -> bool:
    if TOOLS[name].read_only or not args.get("confirm"):
        return True                         # read-only calls and previews need no approval
    print(f"\n--- The agent wants to run {name} with:\n{json.dumps(args, indent=2)}")
    return input("Allow it? [y/N] ").strip().lower() == "y"


def run(task: str) -> str:
    messages = [{"role": "user", "content": task}]
    for step in range(1, MAX_STEPS + 1):
        response = client().messages.create(model=MODEL, max_tokens=2000, system=SYSTEM,
                                            tools=anthropic_tools(), messages=messages)
        messages.append({"role": "assistant", "content": response.content})
        calls = [b for b in response.content if b.type == "tool_use"]
        if not calls:
            return text_of(response)
        results = []
        for call in calls:
            if approved_by_human(call.name, call.input):
                result = run_tool(call.name, call.input)
            else:
                result = {"ok": False, "error": "The user declined this action. Do not retry it."}
            print(f"[step {step}] {call.name}({json.dumps(call.input)[:80]}) -> ok={result.get('ok')}")
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": to_text(result),
                            "is_error": not result.get("ok", False)})
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached."


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "Which tests failed in the checkout suite, and which ones are flaky?"
    print(run(task))
