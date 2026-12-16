"""Browser tools shared by the explorer agent (Day 31) and the English runner (Day 33).
Your code runs every tool; the model only asks. Guardrails live here, not in the prompt."""
import json
from urllib.parse import urlparse

ALLOWED_HOSTS = {"www.saucedemo.com"}
MAX_TEXT = 2500

TOOL_SPECS = {
    "open_page": {
        "name": "open_page",
        "description": "Open a URL in the browser. Returns the page title, URL and visible text (trimmed).",
        "input_schema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    },
    "list_elements": {
        "name": "list_elements",
        "description": "List visible buttons, links, inputs and dropdowns, each with a CSS locator "
                       "to use with fill or click. Call it before interacting with a new page.",
        "input_schema": {"type": "object", "properties": {}},
    },
    "fill": {
        "name": "fill",
        "description": "Type text into the input matching a CSS locator.",
        "input_schema": {"type": "object",
                         "properties": {"locator": {"type": "string"}, "text": {"type": "string"}},
                         "required": ["locator", "text"]},
    },
    "click": {
        "name": "click",
        "description": "Click the element matching a CSS locator. Returns the new URL and visible text.",
        "input_schema": {"type": "object", "properties": {"locator": {"type": "string"}}, "required": ["locator"]},
    },
    "check_text": {
        "name": "check_text",
        "description": "Check whether this exact text is visible on the current page. Returns true or false.",
        "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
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
    return urlparse(url).hostname in ALLOWED_HOSTS


def page_text(page) -> str:
    return f"Title: {page.title()}\nURL: {page.url}\nVisible text:\n{page.inner_text('body')[:MAX_TEXT]}"


def run_tool(page, name: str, args: dict) -> str:
    """Run one tool. Errors come back as text so the model can try something else."""
    try:
        if name == "open_page":
            if not is_allowed(args["url"]):
                return f"Refused: {args['url']} is not an allowed site. Allowed: {sorted(ALLOWED_HOSTS)}"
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
                return f"Refused: the click led to {page.url}, which is not allowed. Go back to an allowed page."
            return page_text(page)
        if name == "check_text":
            return str(page.get_by_text(args["text"], exact=True).first.is_visible())
        return f"Unknown tool: {name}"
    except Exception as error:  # noqa: BLE001 - every tool error is reported to the model
        return f"Error running {name}: {error}"
