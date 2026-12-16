"""Browser tools for agents (Module 5). The model asks; this code decides and acts. Guardrails live HERE."""
import json
from urllib.parse import urlparse

from copilot import config

TOOLS = {
    "open_page": {"name": "open_page",
                  "description": "Open a URL in the browser. Returns the page title, URL and visible text (trimmed).",
                  "input_schema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
    "list_elements": {"name": "list_elements",
                      "description": "List visible buttons, links, inputs and dropdowns, each with a CSS locator "
                                     "for fill or click. Call it before interacting with a new page.",
                      "input_schema": {"type": "object", "properties": {}}},
    "fill": {"name": "fill", "description": "Type text into the input matching a CSS locator.",
             "input_schema": {"type": "object", "properties": {"locator": {"type": "string"}, "text": {"type": "string"}},
                              "required": ["locator", "text"]}},
    "click": {"name": "click", "description": "Click the element matching a CSS locator. Returns the new page text.",
              "input_schema": {"type": "object", "properties": {"locator": {"type": "string"}}, "required": ["locator"]}},
    "check_text": {"name": "check_text", "description": "Is this exact text visible on the current page? true or false.",
                   "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "finish_test": {"name": "finish_test", "description": "Record the final verdict. Call once, at the end.",
                    "input_schema": {"type": "object",
                                     "properties": {"status": {"type": "string", "enum": ["pass", "fail"]},
                                                    "reason": {"type": "string"}},
                                     "required": ["status", "reason"]}},
}

LIST_ELEMENTS_JS = """
() => Array.from(document.querySelectorAll('a, button, input, select, textarea'))
  .filter(e => e.offsetParent !== null).slice(0, 60)
  .map(e => {
    const dt = e.getAttribute('data-test');
    const locator = dt ? `[data-test="${dt}"]` : (e.id ? `#${e.id}` : e.tagName.toLowerCase());
    const label = (e.innerText || e.value || e.placeholder || e.getAttribute('aria-label') || '').trim();
    return {tag: e.tagName.toLowerCase(), label: label.slice(0, 50), locator};
  })
"""


def is_allowed(url: str) -> bool:
    return urlparse(url).hostname in config.ALLOWED_HOSTS


def page_text(page, limit: int = 2500) -> str:
    return f"Title: {page.title()}\nURL: {page.url}\nVisible text:\n{page.inner_text('body')[:limit]}"


def run_tool(page, name: str, args: dict) -> str:
    """Run one tool; errors are returned as text so the model can recover."""
    try:
        if name == "open_page":
            if not is_allowed(args["url"]):
                return f"Refused: {args['url']} is not an allowed site. Allowed: {sorted(config.ALLOWED_HOSTS)}"
            page.goto(args["url"])
            return page_text(page)
        if name == "list_elements":
            return json.dumps(page.evaluate(LIST_ELEMENTS_JS))
        if name == "fill":
            page.locator(args["locator"]).first.fill(args["text"], timeout=5000)
            return f"Filled {args['locator']}"
        if name == "click":
            page.locator(args["locator"]).first.click(timeout=5000)
            page.wait_for_load_state()
            if not is_allowed(page.url):
                page.go_back()
                return "Refused: that click left the allowed site; went back."
            return page_text(page)
        if name == "check_text":
            return str(page.get_by_text(args["text"], exact=True).first.is_visible())
        return f"Unknown tool: {name}"
    except Exception as error:  # noqa: BLE001
        return f"Error running {name}: {error}"
