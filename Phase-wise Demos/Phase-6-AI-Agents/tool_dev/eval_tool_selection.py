"""Day 31: evaluate the TOOLS, not just the code: does the model pick the right tool with the right
arguments, and stay away from tools when none is needed? Re-run it whenever you edit a description.

    python -m tool_dev.eval_tool_selection          (needs Claude access; about 12 short calls)
"""
from common.llm import SMALL_MODEL, client
from tool_dev.adapters import anthropic_tools

# (question, expected tool or None, argument values that must be present)
CASES = [
    ("Which tests failed in the checkout suite?", "search_test_results", {"status": "failed", "suite": "checkout"}),
    ("Show me the flaky tests.", "search_test_results", {"status": "flaky"}),
    ("Did anything time out in the last run?", "search_test_results", {}),
    ("Were any login tests skipped?", "search_test_results", {"suite": "login", "status": "skipped"}),
    ("List every test that passed.", "search_test_results", {"status": "passed"}),
    ("Draft a Critical bug for TC-022: Finish does not complete the order for error_user. Steps: log in as "
     "error_user, add an item, check out, click Finish. Expected a thank-you page; actual nothing happens. "
     "Just preview it.", "create_bug_draft", {"test_id": "TC-022", "severity": "Critical"}),
    ("Write a bug preview for TC-020, Major: the last name field loses text on checkout step one. Steps: "
     "open checkout, type Smith in last name. Expected the text stays; actual it is cleared.",
     "create_bug_draft", {"test_id": "TC-020", "severity": "Major"}),
    ("What is the difference between severity and priority?", None, {}),
    ("Explain what a flaky test is in one sentence.", None, {}),
    ("Write a haiku about regression testing.", None, {}),
]


def first_tool_call(question: str):
    response = client().messages.create(model=SMALL_MODEL, max_tokens=1000, tools=anthropic_tools(),
                                        messages=[{"role": "user", "content": question}])
    return next(((b.name, b.input) for b in response.content if b.type == "tool_use"), (None, {}))


def evaluate() -> float:
    passed = 0
    for question, want_tool, want_args in CASES:
        tool, args = first_tool_call(question)
        right_tool = tool == want_tool
        right_args = all(args.get(k) == v for k, v in want_args.items())
        never_confirms = not (tool == "create_bug_draft" and args.get("confirm"))   # preview first, always
        ok = right_tool and right_args and never_confirms
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {question[:55]:55}  -> {tool} {args if not ok else ''}")
    accuracy = passed / len(CASES)
    print(f"\nTool-selection accuracy: {passed}/{len(CASES)} = {accuracy:.0%}")
    return accuracy


if __name__ == "__main__":
    raise SystemExit(0 if evaluate() >= 0.9 else 1)
