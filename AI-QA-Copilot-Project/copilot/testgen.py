"""Test generation (Module 4): requirement -> test cases -> Excel/CSV/Gherkin, and test case -> Playwright code
that is statically checked, run in a separate process, and kept only if it passes."""
import ast
import re
import subprocess
import sys
from dataclasses import dataclass
from io import BytesIO

from copilot import app_profile, config, guardrails
from copilot.llm import LLM
from copilot.rag.index import format_context, retrieve
from copilot.schemas import GeneratedTest, TestCase, TestSuite

# ---------- test cases ----------


def generate_test_cases(requirement: str, llm: LLM, count: int = 12) -> tuple[TestSuite | None, list[dict]]:
    checked = guardrails.check_input(requirement)
    chunks = retrieve(checked.text, k=4)
    user = (f"Write {count} test cases.\n<requirement>\n{checked.text}\n</requirement>\n\n"
            f"<context>\n{format_context(chunks)}\n</context>")
    return llm.structured("generate_test_cases", "test_generation", user, TestSuite), chunks


def to_rows(suite: TestSuite) -> list[dict]:
    return [{"ID": tc.id, "Title": tc.title, "Preconditions": tc.preconditions,
             "Steps": "\n".join(f"{i}. {s}" for i, s in enumerate(tc.steps, 1)),
             "Expected Result": tc.expected_result, "Priority": tc.priority, "Type": tc.type,
             "Source": tc.source} for tc in suite.test_cases]


def to_excel(suite: TestSuite) -> bytes:
    import pandas as pd
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame(to_rows(suite)).to_excel(writer, sheet_name="Test Cases", index=False)
        pd.DataFrame({"Question": suite.questions}).to_excel(writer, sheet_name="Questions", index=False)
    return buffer.getvalue()


def to_gherkin(suite: TestSuite, feature: str = "Generated feature") -> str:
    lines = [f"Feature: {feature}", ""]
    for tc in suite.test_cases:
        lines.append(f"  @{tc.priority.lower()} @{tc.type.lower()}")
        lines.append(f"  Scenario: {tc.id} {tc.title}")
        lines.append(f"    Given {tc.preconditions}")
        for i, step in enumerate(tc.steps):
            lines.append(f"    {'When' if i == 0 else 'And'} {step}")
        lines.append(f"    Then {tc.expected_result}")
        lines.append("")
    return "\n".join(lines)

# ---------- code generation with checks ----------


FORBIDDEN_CALLS = {"eval", "exec", "open", "compile", "__import__"}
ALLOWED_IMPORTS = {"re", "pytest", "playwright.sync_api"}


@dataclass
class CodeCheck:
    ok: bool
    problems: list[str]


def check_generated_code(code: str) -> CodeCheck:
    """Static checks before ANY generated code runs: syntax, imports, dangerous calls, sleeps, URLs, assertions."""
    problems = []
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return CodeCheck(False, [f"Syntax error: {error.msg} (line {error.lineno})"])
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            problems += [f"Import not allowed: {a.name}" for a in node.names if a.name not in ALLOWED_IMPORTS]
        elif isinstance(node, ast.ImportFrom) and node.module not in ALLOWED_IMPORTS:
            problems.append(f"Import not allowed: {node.module}")
        elif isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            if name in FORBIDDEN_CALLS:
                problems.append(f"Forbidden call: {name}()")
            if name == "sleep":
                problems.append("time.sleep is not allowed: use expect()")
            if name == "wait_for_timeout":
                problems.append("wait_for_timeout is a hidden sleep: use expect()")
        elif isinstance(node, ast.Try):
            problems.append("try/except is not allowed: it can hide failures")
    tests = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    if len(tests) != 1:
        problems.append(f"Expected exactly one test function, found {len(tests)}")
    if "expect(" not in code:
        problems.append("No expect(...) assertion: the test could never fail")
    for url in re.findall(r"https?://[^\s\"')]+", code):
        if re.sub(r"https?://", "", url).split("/")[0] not in config.ALLOWED_HOSTS:
            problems.append(f"URL not allowed: {url}")
    return CodeCheck(not problems, problems)


def generate_playwright_test(case: TestCase, llm: LLM) -> GeneratedTest | None:
    user = (f"Manual test case {case.id}: {case.title}\nPreconditions: {case.preconditions}\n"
            f"Steps:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(case.steps, 1)) +
            f"\nExpected result: {case.expected_result}")
    return llm.structured("generate_playwright", "playwright_codegen", user, GeneratedTest, **codegen_values())


def codegen_values(profile: dict | None = None) -> dict:
    """Prompt values from the app profile: base URL, login steps and the live element map (Module 4)."""
    profile = profile or app_profile.load_profile()
    return {"base_url": profile["base_url"], "login_steps": app_profile.steps_as_code(profile.get("login_steps", [])),
            "app_map": app_profile.app_map_text(profile)}


@dataclass
class RunResult:
    passed: bool
    output: str
    path: str


def run_generated_test(generated: GeneratedTest, timeout: int = 120) -> RunResult:
    """Write the test to generated_tests/ and run it with pytest in a SEPARATE process, with a timeout."""
    slug = re.sub(r"[^a-z0-9_]", "_", generated.filename_slug.lower())[:60] or "case"
    path = config.GENERATED_TESTS_DIR / f"test_gen_{slug}.py"
    path.write_text(generated.code, encoding="utf-8")
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", str(path), "-q", "-p", "no:cacheprovider",
                                 "-o", "addopts=", "--tracing", "retain-on-failure"],
                                cwd=config.GENERATED_TESTS_DIR, capture_output=True, text=True, timeout=timeout)
        return RunResult(result.returncode == 0, result.stdout[-3000:], str(path))
    except subprocess.TimeoutExpired:
        return RunResult(False, f"Timed out after {timeout} s", str(path))


def generate_check_run(case: TestCase, llm: LLM, keep_failing: bool = False) -> dict:
    """The full loop: generate -> static check -> run -> keep only if it passes."""
    generated = generate_playwright_test(case, llm)
    if generated is None:
        return {"case": case.id, "status": "refused"}
    check = check_generated_code(generated.code)
    if not check.ok:
        return {"case": case.id, "status": "rejected", "problems": check.problems, "code": generated.code}
    run = run_generated_test(generated)
    if not run.passed and not keep_failing:
        from pathlib import Path
        Path(run.path).unlink(missing_ok=True)
    return {"case": case.id, "status": "passed" if run.passed else "failed", "output": run.output,
            "path": run.path, "code": generated.code}
