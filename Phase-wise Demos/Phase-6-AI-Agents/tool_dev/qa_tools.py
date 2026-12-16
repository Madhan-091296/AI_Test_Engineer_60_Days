"""Day 31: two tools built the way production tools should be.

    search_test_results  read-only: filter the latest run's results
    create_bug_draft     changes state: drafts a bug, so it has a confirmation step and is idempotent

Each tool is defined ONCE: a pydantic input model (the contract), a description (what the model reads to
decide when to call it) and a plain Python function. adapters.py turns that one definition into a Claude
tool, a Bedrock Agent function, a LangChain tool and an MCP tool, so the contract cannot drift between them.

Rules this file follows (the checklist from the notes):
  1. Validate every input against the model; reject with a message the model can act on.
  2. Never raise to the caller: always return {"ok": ..., ...} so the agent loop keeps going.
  3. Bound the output: limits, truncated long text, a "truncated" flag and a hint for the next call.
  4. Actions that change state need confirm=True, and repeating them must not create duplicates.
  5. Version the tool, so an eval result can be tied to the exact tool contract that produced it.
"""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Literal

from pydantic import BaseModel, Field, ValidationError

TOOL_VERSION = "1.0.0"
RESULTS_FILE = Path(__file__).parent / "data" / "test_results.json"
MAX_ERROR_CHARS = 120          # long stack traces waste the model's context; trim them
MAX_OUTPUT_CHARS = 4000        # hard cap on anything a tool returns

Status = Literal["passed", "failed", "flaky", "skipped"]
Severity = Literal["Critical", "Major", "Minor", "Trivial"]


# ---------------------------------------------------------------- input contracts
class SearchResultsInput(BaseModel):
    """Filters for the latest test run. All filters are optional and combine with AND."""
    status: Status | None = Field(None, description="Only results with this status.")
    suite: str | None = Field(None, max_length=50, description="Only this suite, e.g. 'checkout', 'login'.")
    text: str | None = Field(None, max_length=100,
                             description="Case-insensitive words to find in the test name or error message.")
    limit: int = Field(10, ge=1, le=50, description="Maximum results to return (1-50).")

    model_config = {"extra": "forbid"}


class CreateBugDraftInput(BaseModel):
    """A bug draft linked to one failing test. Nothing is saved until confirm is true."""
    test_id: str = Field(..., pattern=r"^TC-\d{3}$", description="The failing test, e.g. 'TC-022'.")
    title: str = Field(..., min_length=10, max_length=120,
                       description="One line: what is wrong, where, for whom.")
    steps: list[str] = Field(..., min_length=1, max_length=15, description="Steps to reproduce, in order.")
    expected: str = Field(..., min_length=3, max_length=300, description="What should happen.")
    actual: str = Field(..., min_length=3, max_length=300, description="What happens instead.")
    severity: Severity = Field(..., description="Critical, Major, Minor or Trivial.")
    confirm: bool = Field(False, description="false = preview only. Set true ONLY after the user approved the preview.")

    model_config = {"extra": "forbid"}


# ---------------------------------------------------------------- data access
def load_results(path: Path = RESULTS_FILE) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


class BugStore:
    """In-memory bug tracker stand-in. Swap for Jira/GitHub calls in real life; keep the same behaviour."""

    def __init__(self):
        self.bugs: dict[str, dict] = {}       # bug id -> bug
        self.by_test: dict[str, str] = {}     # test id -> bug id (gives idempotency)

    def create(self, bug: dict) -> tuple[str, bool]:
        """Return (bug_id, created). A second draft for the same test returns the existing bug."""
        if bug["test_id"] in self.by_test:
            return self.by_test[bug["test_id"]], False
        bug_id = f"BUG-{201 + len(self.bugs)}"
        self.bugs[bug_id] = {"id": bug_id, **bug}
        self.by_test[bug["test_id"]] = bug_id
        return bug_id, True


STORE = BugStore()


# ---------------------------------------------------------------- the tools
def _trim(text: str, limit: int = MAX_ERROR_CHARS) -> str:
    return text if len(text) <= limit else text[: limit - 3] + "..."


def search_test_results(inp: SearchResultsInput) -> dict:
    rows = load_results()
    if inp.status:
        rows = [r for r in rows if r["status"] == inp.status]
    if inp.suite:
        rows = [r for r in rows if r["suite"].lower() == inp.suite.strip().lower()]
    if inp.text:
        words = inp.text.lower().split()
        rows = [r for r in rows if all(w in (r["name"] + " " + r["error"]).lower() for w in words)]
    total = len(rows)
    shown = [{**r, "error": _trim(r["error"])} for r in rows[: inp.limit]]
    result = {"total": total, "returned": len(shown), "truncated": total > len(shown), "results": shown}
    if total == 0:
        suites = sorted({r["suite"] for r in load_results()})
        result["hint"] = f"No matches. Known suites: {', '.join(suites)}. Try fewer filters."
    elif result["truncated"]:
        result["hint"] = f"Showing {len(shown)} of {total}. Raise limit or add filters to see the rest."
    return result


def create_bug_draft(inp: CreateBugDraftInput, store: BugStore | None = None) -> dict:
    store = store or STORE
    known = {r["test_id"]: r for r in load_results()}
    if inp.test_id not in known:
        return {"ok": False, "error": f"Unknown test_id {inp.test_id}. Call search_test_results first."}
    if known[inp.test_id]["status"] not in ("failed", "flaky"):
        return {"ok": False, "error": f"{inp.test_id} has status '{known[inp.test_id]['status']}'. "
                                      "Bugs are only drafted for failed or flaky tests."}
    bug = inp.model_dump(exclude={"confirm"})
    if not inp.confirm:
        return {"ok": True, "needs_confirmation": True, "preview": bug,
                "message": "Show this preview to the user. Call again with confirm=true only if they approve."}
    bug_id, created = store.create(bug)
    return {"ok": True, "bug_id": bug_id, "created": created,
            "message": "Bug created." if created else f"A bug for {inp.test_id} already exists: {bug_id}. Not duplicated."}


# ---------------------------------------------------------------- registry and the single entry point
@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_model: type[BaseModel]
    func: Callable[[BaseModel], dict]
    read_only: bool


TOOLS: dict[str, ToolSpec] = {t.name: t for t in [
    ToolSpec(
        name="search_test_results",
        description=("Search the latest automated test run. Use it to answer questions about which tests "
                     "failed, passed, were flaky or skipped, filtered by suite or by words in the test name or "
                     "error. Returns at most `limit` results plus the total count; error text is shortened. "
                     "Read-only."),
        input_model=SearchResultsInput, func=search_test_results, read_only=True),
    ToolSpec(
        name="create_bug_draft",
        description=("Draft a bug report for ONE failed or flaky test. First call with confirm=false to get a "
                     "preview and show it to the user; call again with confirm=true only after the user "
                     "approves. Calling twice for the same test never creates a duplicate. Do not use it for "
                     "passed or skipped tests."),
        input_model=CreateBugDraftInput, func=create_bug_draft, read_only=False),
]}


def field_errors(exc: ValidationError) -> list[dict]:
    return [{"field": ".".join(str(p) for p in e["loc"]) or "(input)", "problem": e["msg"]} for e in exc.errors()]


def run_tool(name: str, args: dict | None) -> dict:
    """The one way every adapter runs a tool. Never raises; always returns a JSON-safe dict."""
    spec = TOOLS.get(name)
    if spec is None:
        return {"ok": False, "error": f"Unknown tool '{name}'. Available: {', '.join(TOOLS)}."}
    try:
        inp = spec.input_model.model_validate(args or {})
    except ValidationError as exc:
        return {"ok": False, "error": "Invalid input. Fix these fields and call again.", "details": field_errors(exc)}
    try:
        result = spec.func(inp)
    except Exception as exc:  # a bug in the tool must not crash the agent loop
        return {"ok": False, "error": f"Tool failed: {type(exc).__name__}. Try again later or report it."}
    result.setdefault("ok", True)
    result["tool_version"] = TOOL_VERSION
    return result


def to_text(result: dict) -> str:
    """Serialise a result for the model, within the output cap."""
    text = json.dumps(result, ensure_ascii=False)
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    # still valid JSON, and it tells the model what to do next
    return json.dumps({"ok": result.get("ok", True), "truncated": True,
                       "hint": "Output too large. Use a smaller limit or more filters.",
                       "partial": text[: MAX_OUTPUT_CHARS // 2]}, ensure_ascii=False)
