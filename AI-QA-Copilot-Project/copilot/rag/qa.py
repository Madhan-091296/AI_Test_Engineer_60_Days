"""Grounded Q&A over the knowledge base (Module 3): retrieve -> answer with citations -> verify citations."""
from copilot import guardrails
from copilot.llm import LLM
from copilot.rag.index import format_context, retrieve
from copilot.schemas import GroundedAnswer


def ask(question: str, llm: LLM, k: int = 4) -> dict:
    checked = guardrails.check_input(question, max_chars=2000)
    chunks = retrieve(checked.text, k=k)
    user = f"<context>\n{format_context(chunks)}\n</context>\n\nQuestion: {checked.text}"
    result: GroundedAnswer | None = llm.structured("ask_docs", "grounded_qa", user, GroundedAnswer)
    if result is None:
        return {"answer": "[REFUSED]", "citations": [], "enough_context": False, "chunks": chunks,
                "invalid_citations": [], "input_check": checked}
    return {
        "answer": result.answer,
        "citations": result.cited_chunk_ids,
        "enough_context": result.enough_context,
        "invalid_citations": guardrails.invalid_citations(result.cited_chunk_ids, [c["id"] for c in chunks]),
        "chunks": chunks,
        "input_check": checked,
    }
