"""Requirement analysis (Module 2): ambiguities, missing scenarios and questions, with retrieved context."""
from copilot import guardrails
from copilot.llm import LLM
from copilot.rag.index import format_context, retrieve
from copilot.schemas import RequirementAnalysis


def analyse(requirement: str, llm: LLM) -> tuple[RequirementAnalysis | None, dict]:
    checked = guardrails.check_input(requirement)
    chunks = retrieve(checked.text, k=3)
    user = (f"<requirement>\n{checked.text}\n</requirement>\n\n"
            f"Related existing documentation (for consistency checks):\n<context>\n{format_context(chunks)}\n</context>")
    result = llm.structured("analyse_requirement", "requirement_analysis", user, RequirementAnalysis)
    return result, {"input_check": checked, "chunks": chunks}
