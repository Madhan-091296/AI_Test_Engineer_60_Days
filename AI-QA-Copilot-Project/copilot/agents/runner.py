"""Plain-English test runner agent (Module 5): the agent loop with tools, limits, grounded checks and a verdict."""
import time

from copilot import prompt_store
from copilot.agents.browser_tools import TOOLS, run_tool
from copilot.llm import LLM

MAX_STEPS = 20
AGENT_TOOLS = [TOOLS[n] for n in ("open_page", "list_elements", "fill", "click", "check_text", "finish_test")]


def final_status(verdict: dict | None) -> tuple[str, str]:
    """No verdict is an ERROR, never a pass."""
    if not verdict or verdict.get("status") not in ("pass", "fail"):
        return "error", "Agent did not reach a valid verdict"
    return verdict["status"], verdict.get("reason", "")


def run_english_test(name: str, steps: str, page, llm: LLM, max_steps: int = MAX_STEPS) -> dict:
    """Decide -> act -> observe until finish_test, a final answer, or the step limit."""
    _, system = prompt_store.load("english_runner")
    messages = [{"role": "user", "content": f"Test: {name}\n{steps}"}]
    log, verdict, tokens, started = [], None, 0, time.time()
    for _ in range(max_steps):
        response = llm.tool_step("english_test", system, messages, AGENT_TOOLS)
        tokens += response.usage.input_tokens + response.usage.output_tokens
        messages.append({"role": "assistant", "content": response.content})   # keep the full turn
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
        messages.append({"role": "user", "content": results})               # all results in ONE message
        if verdict:
            break
    status, reason = final_status(verdict)
    return {"test": name, "status": status, "reason": reason, "steps": len(log),
            "seconds": round(time.time() - started, 1), "tokens": tokens, "log": log}


def run_suite(tests: list[dict], llm: LLM, headless: bool = True) -> list[dict]:
    from playwright.sync_api import sync_playwright
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        for t in tests:
            page = browser.new_page()                       # fresh page per test: independent tests
            r = run_english_test(t["name"], t["steps"], page, llm)
            r["expected"] = t.get("expected")
            results.append(r)
            page.close()
        browser.close()
    return results
