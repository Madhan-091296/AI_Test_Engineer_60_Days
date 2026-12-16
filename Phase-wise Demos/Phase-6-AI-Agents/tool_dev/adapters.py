"""Day 31: one tool definition (qa_tools.TOOLS) -> every platform the course uses.

    anthropic_tools()        Claude Messages API  tools=[...]                       (Day 30-31)
    bedrock_functions()      Bedrock Agent action group functionSchema              (Day 36)
    from_bedrock(params)     Bedrock's [{name, type, value}] strings -> our dict    (Day 36)
    langchain_tools()        LangChain StructuredTool list for create_agent         (Day 35)
    build_mcp_server()       MCP server for Claude Code / Desktop / Inspector      (Day 32)

Run the MCP server:   mcp dev tool_dev/adapters.py     (or: python -m tool_dev.adapters)
"""
import inspect
import json
import sys
from pathlib import Path
from typing import Annotated

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # so `mcp dev tool_dev/adapters.py` works too
from tool_dev.qa_tools import TOOLS, ToolSpec, field_errors, run_tool, to_text


# ---------------------------------------------------------------- Claude
def anthropic_tools() -> list[dict]:
    """The input schema IS the pydantic model's JSON Schema: constraints (enum, maxLength, minimum,
    pattern) travel to the model, which then makes fewer invalid calls."""
    return [{"name": t.name, "description": t.description, "input_schema": t.input_model.model_json_schema()}
            for t in TOOLS.values()]


# ---------------------------------------------------------------- Amazon Bedrock Agents
_BEDROCK_TYPES = {"string": "string", "integer": "integer", "number": "number", "boolean": "boolean",
                  "array": "array"}


def _flat(prop: dict) -> tuple[str, str]:
    """Bedrock function parameters are flat and simple: fold enums and limits into the description."""
    options = prop.get("anyOf", [prop])
    main = next(o for o in options if o.get("type") != "null")
    kind = _BEDROCK_TYPES[main["type"]]
    extra = []
    if "enum" in main:
        extra.append("one of: " + ", ".join(main["enum"]))
    for key, label in (("maxLength", "max length"), ("minimum", "min"), ("maximum", "max"), ("pattern", "format")):
        if key in main:
            extra.append(f"{label} {main[key]}")
    if kind == "array":
        extra.append('send as a JSON list, e.g. ["step 1", "step 2"]')
    desc = prop.get("description", "") + (f" ({'; '.join(extra)})" if extra else "")
    return kind, desc


def bedrock_functions() -> list[dict]:
    functions = []
    for t in TOOLS.values():
        schema = t.input_model.model_json_schema()
        required = set(schema.get("required", []))
        params = {}
        for name, prop in schema["properties"].items():
            kind, desc = _flat(prop)
            params[name] = {"type": kind, "description": desc, "required": name in required}
        functions.append({"name": t.name, "description": t.description, "parameters": params})
    return functions


def from_bedrock(parameters: list[dict] | None) -> dict:
    """Bedrock sends every value as a string. Arrays arrive as text; pydantic coerces numbers and booleans."""
    args = {}
    for p in parameters or []:
        value = p.get("value")
        if p.get("type") == "array" and isinstance(value, str):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                value = [v.strip() for v in value.strip("[]").split(",") if v.strip()]
        args[p["name"]] = value
    return args


# ---------------------------------------------------------------- LangChain
def langchain_tools() -> list:
    from langchain_core.tools import StructuredTool

    def make(spec: ToolSpec):
        def call(**kwargs) -> str:
            return to_text(run_tool(spec.name, kwargs))
        return StructuredTool.from_function(
            func=call, name=spec.name, description=spec.description, args_schema=spec.input_model,
            # invalid input goes back to the model as text instead of raising
            handle_validation_error=lambda e: to_text({"ok": False, "error": "Invalid input. Fix these fields and call again.",
                                                       "details": field_errors(e) if hasattr(e, "errors") else str(e)}))
    return [make(t) for t in TOOLS.values()]


# ---------------------------------------------------------------- MCP
def _signature(spec: ToolSpec) -> inspect.Signature:
    """Give the wrapper a real signature built from the pydantic fields, so the MCP schema keeps every
    constraint and description without writing the tool a second time."""
    params = []
    for name, field in spec.input_model.model_fields.items():
        default = inspect.Parameter.empty if field.is_required() else field.default
        params.append(inspect.Parameter(name, inspect.Parameter.KEYWORD_ONLY, default=default,
                                        annotation=Annotated[field.annotation, field]))
    params.sort(key=lambda p: p.default is not inspect.Parameter.empty)   # required first
    return inspect.Signature(params)


def build_mcp_server():
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ToolAnnotations

    server = MCPServer("qa-tools")
    for spec in TOOLS.values():
        def call(_spec=spec, **kwargs) -> str:
            result = run_tool(_spec.name, kwargs)
            if not result.get("ok", False):
                raise ToolError(to_text(result))       # MCP clients see isError: true plus the message
            return to_text(result)
        call.__signature__ = _signature(spec)
        server.add_tool(call, name=spec.name, description=spec.description,
                        annotations=ToolAnnotations(readOnlyHint=spec.read_only, destructiveHint=False,
                                                    idempotentHint=True))
    return server


try:
    mcp = build_mcp_server()         # `mcp dev tool_dev/adapters.py` looks for a variable called mcp
except ImportError:                  # the mcp package is optional for the rest of this file
    mcp = None

if __name__ == "__main__":
    mcp.run()
