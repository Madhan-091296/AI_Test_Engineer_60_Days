"""Day 33: run plain-English test cases with a browser agent and write a report.
Run from the project root:  python -m agents.english_runner [--runs 3]
"""
import argparse
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from agents.browser_tools import TOOL_SPECS, run_tool
from common.llm import MODEL, client, usage_tokens

MAX_STEPS = 20
TESTS_FILE = Path(__file__).resolve().parent / "english_tests.json"

SYSTEM_PROMPT = """You are a test execution agent. Execute the test steps exactly, in order, using the tools.
Rules:
- Before interacting with a new page, call list_elements to get real locators. Never guess locators.
- To check the expected result, call check_text with the exact expected text.
- Decide the verdict ONLY from tool results. If a step cannot be done, the test fails.
- Finish by calling finish_test exactly once with status "pass" or "fail" and a one-sentence reason."""

FINISH_TOOL = {
    "name": "finish_test",
    "description": "Record the final verdict. Call once, at the end.",
    "input_schema": {"type": "object",
                     "properties": {"status": {"type": "string", "enum": ["pass", "fail"]},
                                    "reason": {"type": "string"}},
                     "required": ["status", "reason"]},
}
TOOLS = [TOOL_SPECS[n] for n in ("open_page", "list_elements", "fill", "click", "check_text")] + [FINISH_TOOL]


def final_status(verdict: dict | None) -> tuple[str, str]:
    """No verdict is an ERROR, never a pass: a confused or crashed agent must not produce green tests."""
    if not verdict or verdict.get("status") not in ("pass", "fail"):
        return "error", "Agent did not reach a valid verdict"
    return verdict["status"], verdict.get("reason", "")


def run_test(browser, name: str, steps: str) -> dict:
    page = browser.new_page()
    messages = [{"role": "user", "content": f"Test: {name}\n{steps}"}]
    log, verdict, tokens, started = [], None, 0, time.time()
    for _ in range(MAX_STEPS):
        response = client().messages.create(model=MODEL, max_tokens=16000, system=SYSTEM_PROMPT,
                                            tools=TOOLS, messages=messages)
        tokens += usage_tokens(response)
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            break
        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            if block.name == "finish_test":
                verdict, result = block.input, "recorded"
            else:
                result = run_tool(page, block.name, block.input)
            log.append({"tool": block.name, "input": block.input, "result": result[:200]})
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
        messages.append({"role": "user", "content": results})
        if verdict:
            break
    Path("reports").mkdir(exist_ok=True)
    page.screenshot(path=f"reports/{name.replace(' ', '_')}.png")
    page.close()
    status, reason = final_status(verdict)
    return {"test": name, "status": status, "reason": reason, "steps": len(log),
            "seconds": round(time.time() - started, 1), "tokens": tokens, "log": log}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=1, help="run every test N times to measure consistency")
    args = parser.parse_args()
    tests = json.loads(TESTS_FILE.read_text(encoding="utf-8"))
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for run in range(1, args.runs + 1):
            for t in tests:
                r = run_test(browser, t["name"], t["steps"])
                r["run"], r["expected"] = run, t["expected"]
                results.append(r)
                mark = "OK " if r["status"] == t["expected"] else "!! "
                print(f"{mark}run {run} {r['status'].upper():5} {t['name']} "
                      f"({r['steps']} steps, {r['seconds']} s, {r['tokens']} tokens) - {r['reason']}")
        browser.close()
    Path("reports/english_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    wrong = [r for r in results if r["status"] != r["expected"]]
    print(f"\nVerdict accuracy: {len(results) - len(wrong)}/{len(results)}  "
          f"(false passes: {sum(r['status'] == 'pass' and r['expected'] == 'fail' for r in results)})")


if __name__ == "__main__":
    main()
