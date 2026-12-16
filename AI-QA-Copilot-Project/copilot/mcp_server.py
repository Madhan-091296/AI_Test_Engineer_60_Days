"""MCP server (Module 8): the copilot's skills as tools for any MCP client (Claude Desktop, Claude Code, VS Code).

Inspect:   mcp dev copilot/mcp_server.py
Register:  claude mcp add qa-copilot -- <venv python> <absolute path>/copilot/mcp_server.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # allow `python copilot/mcp_server.py`

from mcp.server.mcpserver import MCPServer  # noqa: E402  (mcp 2.x; FastMCP in 1.x)

from copilot import analysis, testgen, triage  # noqa: E402
from copilot.llm import LLM  # noqa: E402
from copilot.rag import qa  # noqa: E402
from copilot.rag.index import retrieve  # noqa: E402
from copilot.tracing import Tracer, summarise  # noqa: E402

mcp = MCPServer("qa-copilot")
_llm = LLM()


@mcp.tool()
def search_docs(query: str) -> str:
    """Search the QA knowledge base (requirements, policies, process). Returns the best chunks with ids. No AI cost."""
    return json.dumps(retrieve(query[:500]), indent=1)


@mcp.tool()
def ask_docs(question: str) -> str:
    """Answer a question from the knowledge base with citations; says 'I don't know' if not covered."""
    r = qa.ask(question, _llm)
    return json.dumps({k: r[k] for k in ("answer", "citations", "enough_context", "invalid_citations")})


@mcp.tool()
def analyse_requirement(requirement: str) -> str:
    """Find ambiguities, missing scenarios and clarification questions in a requirement."""
    result, _ = analysis.analyse(requirement, _llm)
    return result.model_dump_json(indent=1) if result else "The model declined."


@mcp.tool()
def generate_test_cases(requirement: str, count: int = 10) -> str:
    """Generate test cases (JSON) for a requirement, grounded in the knowledge base."""
    suite, _ = testgen.generate_test_cases(requirement, _llm, count=max(1, min(count, 30)))
    return suite.model_dump_json(indent=1) if suite else "The model declined."


@mcp.tool()
def find_duplicate_bugs(title: str, details: str = "") -> str:
    """Find known bugs similar to a new one (semantic search, no AI cost). A person confirms duplicates."""
    return json.dumps(triage.find_duplicates(title[:300], details[:1000]), indent=1)


@mcp.tool()
def usage_summary() -> str:
    """Calls, errors, cost and latency per copilot feature, from the trace log."""
    return json.dumps(summarise(Tracer().read()), indent=1)


if __name__ == "__main__":
    mcp.run()
