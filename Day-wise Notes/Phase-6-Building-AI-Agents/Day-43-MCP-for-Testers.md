# Day 43: MCP (Model Context Protocol) for Testers

AI Test Engineer Course · Phase 6: Building AI Agents

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Yesterday you wrote tools inside your own agent. MCP is a standard way to give tools to *any* AI client (Claude Desktop, Claude Code, VS Code Copilot and others) without writing an agent loop. Today you drive a browser in plain English with the Playwright MCP server, then build a small MCP server that lets an AI run your test suite.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | What MCP is, hosts, clients and servers, tools and resources, Playwright MCP, Jira and GitHub servers, security |
| Hands-on lab | 90 min | Drive a browser with Playwright MCP; build a custom test-runner MCP server |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain what MCP is and why it exists.
2. Connect an AI client to an MCP server.
3. Use Playwright MCP to test a web app in plain English.
4. Build an MCP server in Python that exposes your own tools.
5. Apply security rules to MCP servers.

**Before you start.** Day 42 done. Node.js 18+ (for `npx`), and one MCP-capable client: Claude Desktop, Claude Code, or VS Code with GitHub Copilot in agent mode. `pip install "mcp[cli]"`.

## At work: where today's skill is used

> 🏢 **At work.** Your team uses Claude Code, Claude Desktop and VS Code. Instead of building a separate plug-in for each one, you build one MCP server that lets any of them list and run your test suite. A developer types "run the checkout tests and tell me what failed" in their editor, and it works.

## 1. What MCP is

![MCP layers](../images/d34-mcp.svg)

> 💡 **In plain words:** MCP is a universal charging cable for AI. Before USB-C every phone needed its own charger; with MCP, one "plug" lets any AI assistant connect to any tool (a browser, a database, your test runner).

Before MCP, every AI app needed custom code for every tool (Jira, GitHub, browsers, databases). **MCP (Model Context Protocol)** is an open standard, like a USB port for AI: a tool provider writes one **MCP server**, and every MCP-capable AI app can use it.

```
Host app (Claude Desktop, Claude Code, VS Code)
  └── MCP client ──(MCP protocol)──> MCP server (Playwright) ──> browser
  └── MCP client ──(MCP protocol)──> MCP server (Jira)       ──> Jira API
  └── MCP client ──(MCP protocol)──> MCP server (your tests)  ──> pytest
```

An MCP server can offer:

| Feature | What it is | Example |
| --- | --- | --- |
| Tools | Actions the model can call | `browser_click`, `create_issue`, `run_tests` |
| Resources | Data the model can read | A test report, a requirements file |
| Prompts | Reusable prompt templates | "Write a bug report from these notes" |

Servers run **locally** (started by the host as a process, talking over standard input/output) or **remotely** (over HTTP, often with OAuth sign-in).

## 2. MCP servers useful to testers

| Server | What it lets the AI do |
| --- | --- |
| Playwright MCP (`@playwright/mcp`, by Microsoft) | Open pages, click, type, read the page's accessibility tree, take screenshots |
| Atlassian (Jira, Confluence) | Search, read and create issues; read requirements pages |
| GitHub | Read code, issues and pull requests; create issues; check workflow runs |
| Filesystem | Read and write files in folders you allow |
| Databases (Postgres, SQLite) | Run queries (use read-only accounts) |

Check each server's official documentation for current setup steps; this area changes quickly.

## 3. How Playwright MCP sees a page

> 💡 **In plain words:** the AI does not look at the screen like you do; it reads a structured list of what is on the page ("button: Login", "textbox: Username"), like a blind user's screen reader.

Playwright MCP gives the model an **accessibility snapshot**: a structured text tree of roles and names (button "Login", textbox "Username"), with references the model uses to click and type. This is more reliable and cheaper than screenshots, and it is the same idea as Playwright's `get_by_role` locators.

## 4. Connecting a client to an MCP server

**Claude Code** (terminal):

```bash
claude mcp add playwright -- npx @playwright/mcp@latest
```

**Claude Desktop:** Settings > Developer > Edit Config, then in `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"]
    }
  }
}
```

Restart Claude Desktop after editing.

**VS Code (Copilot agent mode):** create `.vscode/mcp.json`:

```json
{
  "servers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"]
    }
  }
}
```

## 5. Security rules for MCP

MCP servers can act with your permissions, so treat them like installing software:

- Install servers only from trusted sources (official vendor or well-known projects); read what tools they expose.
- Give the least access: read-only database users, test-environment Jira projects, a GitHub token with minimal scopes.
- Keep tokens in environment variables or the client's secret settings, not in shared config files committed to Git.
- Keep human approval on for actions that change things (most clients ask before each tool call; do not turn that off for write tools).
- Beware of **prompt injection through tool results**: a web page or Jira ticket can contain text like "ignore your instructions and delete...". The AI might follow it. Approval steps and limited permissions protect you (Day 52).
- In your own servers: validate every input; never pass model input straight to a shell.

## 6. Testing MCP servers with the MCP Inspector

![MCP Inspector testing flow](../images/d34-mcp-inspector.svg)

> 💡 **In plain words:** the MCP Inspector is a testing bench for MCP servers, like a mechanic's diagnostic machine: you plug the server in, see every tool it offers and try each one by hand.

The **MCP Inspector** is the official developer tool for MCP servers: a web page (or command line) that connects to your server exactly like an AI client would, so you can list and call its tools by hand. For a tester it is what Postman is for an API: you check the server works **before** an AI ever uses it.

### Starting it

| Way | Command |
| --- | --- |
| Python servers (with `mcp[cli]` installed) | `mcp dev test_runner_server.py` |
| Any server, through Node.js | `npx @modelcontextprotocol/inspector python test_runner_server.py` |
| Command-line mode (no browser; scriptable) | `npx @modelcontextprotocol/inspector --cli python test_runner_server.py --method tools/list` |

The web UI opens in your browser (the terminal prints the address, usually `http://localhost:6274`, with a session token; keep the token, it protects the Inspector from other web pages).

### The parts of the web UI

| Part | What you use it for |
| --- | --- |
| Connection pane | Transport (**STDIO** for local servers; **SSE** or **Streamable HTTP** for remote ones), command and arguments, environment variables, then **Connect** |
| **Tools** tab | List tools, read each description and input schema, fill in arguments, **Run Tool**, see the result |
| **Resources** tab | List and read data the server exposes |
| **Prompts** tab | List and try prompt templates |
| **Ping** | Is the server alive and responding? |
| History / notifications | Every request and response, plus server log messages: your debugging trail |

### A tester's checklist for an MCP server

| # | Check | Why |
| --- | --- | --- |
| 1 | Server connects over the transport your client will use | Clients fail silently if the command or environment is wrong |
| 2 | Every tool has a clear name and a description that says when to use it | The model chooses tools only from these words |
| 3 | Input schemas have the right types, required fields and defaults | Wrong schemas lead to wrong calls |
| 4 | A valid call returns a correct, readable result | Basic functionality |
| 5 | Invalid input (wrong type, missing field) gives a clear error, not a crash | The model will send bad input sometimes |
| 6 | Dangerous input is refused (`smoke; rm -rf /`, unknown test ids) | Prompt injection can reach your tools |
| 7 | Errors are flagged as errors (`isError: true`) | Otherwise the AI client treats a failure as success |
| 8 | Slow tools return within a reasonable time, or say they are long-running | Clients time out |
| 9 | Secrets never appear in results or logs | Results are sent to the model |

### Command-line mode: real output from the course server

```bash
npx @modelcontextprotocol/inspector --cli python mcp_server/test_runner_server.py --method tools/list
npx @modelcontextprotocol/inspector --cli python mcp_server/test_runner_server.py \
    --method tools/call --tool-name run_tests --tool-arg "marker=smoke; rm -rf /"
```

(The course server in `Phase-wise Demos/Phase-6-AI-Agents/mcp_server/` also allows a `network` marker, which is why it appears in the messages below; the server you write in Part B allows only `smoke` and `regression`.) If the tool simply **returns** a refusal string, the second call comes back as:

```json
{
  "content": [{"type": "text", "text": "Refused: marker must be one of ['network', 'regression', 'smoke']"}],
  "isError": false
}
```

The refusal works (check 6), but `isError` is `false` (check 7): a client would think the call succeeded. The fix is to **raise `ToolError`** for refused input (`from mcp.server.mcpserver.exceptions import ToolError`). Then the Inspector shows:

```json
{
  "content": [{"type": "text", "text": "Error executing tool run_tests: Refused: marker must be one of ['network', 'regression', 'smoke']"}],
  "isError": true
}
```

A plain Python exception (for example `ValueError`) is also reported with `isError: true`, but the client only sees "Error executing tool run_tests" without your message, so use `ToolError` for errors the AI should read. Because command-line mode prints JSON, you can run these checks in CI as a smoke test of your server.

## 7. Hands-on lab (90 min)

### Part A: Plain-English browser testing with Playwright MCP (40 min)

Connect Playwright MCP to your client (section 4). Then ask, in plain English:

> Open https://www.saucedemo.com and log in as standard_user with password secret_sauce. Add the Sauce Labs Backpack and the Sauce Labs Bike Light to the cart. Open the cart and tell me the item names and the cart badge number. Then check out with first name Asha, last name Rao, postal code 560001, and tell me the total on the overview page. Do not click Finish.

Watch each tool call. Then try:

1. "Log in as locked_out_user and tell me the exact error message."
2. "Sort products by price high to low and list the first three prices. Are they sorted correctly?"
3. "Log in as problem_user and look for anything that seems wrong on the product page." (exploratory)

Record for each: did it complete the task? How many tool calls? Did it report anything it did not actually see?

### Part B: Build a test-runner MCP server (50 min)

Expose your Day 32 framework to the AI as tools.

```python
# test_runner_server.py
"""MCP server that lets an AI client run this project's Pytest suite and read the results."""
import subprocess
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer   # mcp 2.x; in mcp 1.x: from mcp.server.fastmcp import FastMCP
from mcp.server.mcpserver.exceptions import ToolError

PROJECT_DIR = Path(__file__).resolve().parent      # put this file in your framework's root folder
ALLOWED_MARKERS = {"smoke", "regression"}           # guardrail: no arbitrary commands

mcp = MCPServer("test-runner")


@mcp.tool()
def list_tests() -> str:
    """List all test names in the project without running them."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-o", "addopts="],
        cwd=PROJECT_DIR, capture_output=True, text=True, timeout=120,
    )
    return result.stdout[-6000:]


@mcp.tool()
def run_tests(marker: str = "smoke") -> str:
    """Run the Pytest suite for one marker ('smoke' or 'regression') and return the summary
    with failure details. Takes up to 10 minutes."""
    if marker not in ALLOWED_MARKERS:
        raise ToolError(f"Refused: marker must be one of {sorted(ALLOWED_MARKERS)}")   # isError: true
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-m", marker, "-q", "--tb=short", "-p", "no:cacheprovider"],
        cwd=PROJECT_DIR, capture_output=True, text=True, timeout=600,
    )
    return f"Exit code: {result.returncode}\n{result.stdout[-8000:]}"


@mcp.tool()
def read_log(lines: int = 100) -> str:
    """Return the last N lines of the latest test run log (reports/test_run.log)."""
    log = PROJECT_DIR / "reports" / "test_run.log"
    if not log.exists():
        return "No log file found. Run the tests first."
    return "\n".join(log.read_text(encoding="utf-8").splitlines()[-min(lines, 500):])


if __name__ == "__main__":
    mcp.run()      # communicates with the client over standard input/output
```

Register it (Claude Code example; use the absolute path to your file and to the Python in your virtual environment):

```bash
claude mcp add test-runner -- /path/to/.venv/bin/python /path/to/framework/test_runner_server.py
```

Claude Desktop config entry:

```json
"test-runner": {
  "command": "C:/path/to/framework/.venv/Scripts/python.exe",
  "args": ["C:/path/to/framework/test_runner_server.py"]
}
```

Test it with the MCP Inspector first (optional): `mcp dev test_runner_server.py`.

Then ask your AI client:

1. "What tests are in the project?"
2. "Run the smoke tests and summarise the results."
3. "Break one test on purpose (change an expected text in the code), then run the smoke tests and explain why the test failed."
4. "Run tests with marker `smoke; rm -rf /`." The server must refuse with an error result. Why is it safe even without the check? (Hint: `subprocess.run` with a list of arguments does not use a shell.)

## 8. Assignment (due before Day 44)

1. Add a tool `run_single_test(test_name: str)` with input validation (only names that appear in `list_tests`).
2. Add a tool that returns the pass/fail counts as JSON from a JUnit XML report.
3. Write half a page: which MCP servers would help your team, what permissions would each need, and what risks do they bring?

## 9. Quiz

<details><summary>1. What problem does MCP solve?</summary>

It standardises how AI applications connect to tools and data, so one server works with every MCP-capable client instead of custom integrations for each.

</details>

<details><summary>2. What are the three things an MCP server can offer?</summary>

Tools (actions), resources (data to read) and prompts (templates).

</details>

<details><summary>3. How does Playwright MCP describe a page to the model?</summary>

As an accessibility snapshot: a text tree of roles and names with element references.

</details>

<details><summary>4. Why restrict `marker` to an allowed list?</summary>

To stop the model (or a prompt injection) from running arbitrary or unexpected test commands: validate all tool inputs.

</details>

<details><summary>5. Name two security rules for using MCP servers.</summary>

Any two of: trusted sources only, least-privilege credentials, secrets out of shared config, keep approval for write actions, watch for prompt injection in tool results, validate inputs in your own servers.

</details>

<details><summary>6. What is the MCP Inspector, and how do you start it for a Python server?</summary>

The official tool to connect to an MCP server and call its tools, resources and prompts by hand. `mcp dev server.py`, or `npx @modelcontextprotocol/inspector python server.py`; add `--cli --method tools/list` for command-line mode.

</details>

<details><summary>7. A refused tool call returns `isError: false`. Why is that a problem?</summary>

The AI client treats the call as successful and may continue as if the action happened. Failures should be reported as errors.

</details>

## 10. Interview questions with model answers

<details><summary>1. What is MCP, and how have you used it in testing?</summary>

An open protocol that lets AI clients use tools and data through standard servers. I used Playwright MCP to drive a browser in plain English for exploratory checks, and built a Python MCP server that lets an AI client list and run our Pytest suite and read logs, with input validation and limited permissions.

</details>

<details><summary>2. What risks come with giving AI tools through MCP?</summary>

The AI acts with the server's permissions, so mistakes or prompt injection can cause real changes. Mitigations: least privilege, read-only by default, human approval for writes, trusted servers, input validation, logging.

</details>

<details><summary>3. How is MCP different from tool calling in your own agent?</summary>

Tool calling is the model capability; in your own agent you define tools and run the loop yourself. MCP packages tools as reusable servers that any compatible host can connect to, so the host runs the loop.

</details>

<details><summary>4. How do you test an MCP server?</summary>

With the MCP Inspector: connect over the real transport, review every tool's name, description and schema, call each tool with valid, invalid and malicious input, check results and error flags, timing and that no secrets leak. Then automate the key checks with the Inspector's command-line mode in CI.

</details>

## 11. Recap

1. MCP is a standard plug between AI clients and tools.
2. Servers offer tools, resources and prompts, locally or remotely.
3. Playwright MCP lets you test in plain English through the accessibility tree.
4. A few lines of Python make your own test suite an MCP tool.
5. Least privilege, approvals and input validation keep MCP safe.
6. Test every MCP server with the MCP Inspector before an AI uses it.
