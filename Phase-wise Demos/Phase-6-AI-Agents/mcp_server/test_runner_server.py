"""Day 32: an MCP server that lets any MCP client (Claude Desktop, Claude Code, VS Code) list and run
a Pytest suite. By default it serves the Phase 4 Playwright framework; set TEST_PROJECT_DIR to change it.

Try it:     mcp dev mcp_server/test_runner_server.py
Register:   claude mcp add test-runner -- <path-to-venv-python> <absolute-path>/mcp_server/test_runner_server.py
"""
import os
import re
import subprocess
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer   # mcp 2.x (in mcp 1.x this was FastMCP)
from mcp.server.mcpserver.exceptions import ToolError

PROJECT_DIR = Path(os.getenv(
    "TEST_PROJECT_DIR",
    Path(__file__).resolve().parents[2] / "Phase-4-Playwright-Framework")).resolve()
ALLOWED_MARKERS = {"smoke", "regression", "network"}
TEST_ID = re.compile(r"^tests/[\w/]+\.py::[\w\[\]\-.]+$")   # e.g. tests/test_login.py::test_valid_login

mcp = MCPServer("test-runner")


def validate_marker(marker: str) -> str | None:
    """Return an error message, or None if the marker is allowed."""
    return None if marker in ALLOWED_MARKERS else f"Refused: marker must be one of {sorted(ALLOWED_MARKERS)}"


def validate_test_id(test_id: str, known: list[str]) -> str | None:
    if not TEST_ID.match(test_id):
        return "Refused: not a valid test id"
    return None if test_id in known else "Refused: unknown test id; call list_tests first"


def _pytest(*args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    # a list of arguments and no shell: model input can never become a shell command
    return subprocess.run([sys.executable, "-m", "pytest", *args, "-p", "no:cacheprovider"],
                          cwd=PROJECT_DIR, capture_output=True, text=True, timeout=timeout)


def collect() -> list[str]:
    out = _pytest("--collect-only", "-q", "-o", "addopts=", timeout=120).stdout   # ignore project -v
    return [line.strip().replace("\\", "/") for line in out.splitlines() if "::" in line]


@mcp.tool()
def list_tests() -> str:
    """List all tests in the project (ids you can pass to run_single_test)."""
    return "\n".join(collect()) or "No tests found."


@mcp.tool()
def run_tests(marker: str = "smoke") -> str:
    """Run the tests for one marker ('smoke', 'regression' or 'network') and return the summary
    with short failure details. Can take a few minutes."""
    if error := validate_marker(marker):
        raise ToolError(error)          # reported to the client with isError: true
    result = _pytest("-m", marker, "-q", "--tb=short")
    return f"Exit code: {result.returncode}\n{result.stdout[-8000:]}"


@mcp.tool()
def run_single_test(test_id: str) -> str:
    """Run one test by its id from list_tests, e.g. tests/test_login.py::test_valid_login[chromium]."""
    if error := validate_test_id(test_id, collect()):
        raise ToolError(error)
    result = _pytest(test_id, "-q", "--tb=long")
    return f"Exit code: {result.returncode}\n{result.stdout[-8000:]}"


if __name__ == "__main__":
    mcp.run()   # talks to the client over standard input/output
