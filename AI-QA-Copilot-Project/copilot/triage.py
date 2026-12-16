"""Bug triage (Module 6): failure evidence -> structured bug report (LLM) + duplicate search (embeddings, no LLM)."""
import json
from functools import lru_cache

from copilot import config, guardrails
from copilot.llm import LLM
from copilot.schemas import BugReport

KNOWN_BUGS_FILE = config.ROOT / "data" / "known_bugs.json"
DUPLICATE_DISTANCE = 0.35   # cosine distance; lower = more similar. Tune it with your own bug history.


def draft_bug_report(evidence: str, llm: LLM) -> tuple[BugReport | None, guardrails.InputCheck]:
    checked = guardrails.check_input(evidence)     # logs often contain emails, tokens, card numbers
    severity_rules = "Use the team's severity definitions from the system prompt."
    report = llm.structured("draft_bug", "bug_report", f"{severity_rules}\n<evidence>\n{checked.text}\n</evidence>",
                            BugReport)
    return report, checked


@lru_cache(maxsize=1)
def _bug_collection():
    import chromadb
    col = chromadb.PersistentClient(path=str(config.DATA_DIR / "chroma")).get_or_create_collection(
        "known_bugs", metadata={"hnsw:space": "cosine"})
    bugs = json.loads(KNOWN_BUGS_FILE.read_text(encoding="utf-8"))
    col.upsert(ids=[b["id"] for b in bugs], documents=[f"{b['title']}. {b['summary']}" for b in bugs],
               metadatas=[{"title": b["title"], "status": b["status"]} for b in bugs])
    return col


def find_duplicates(title: str, details: str = "", k: int = 3) -> list[dict]:
    """Semantic search over known bugs. Same symptom is a CANDIDATE duplicate: a person confirms."""
    result = _bug_collection().query(query_texts=[f"{title}. {details}"], n_results=k)
    return [{"id": i, "title": m["title"], "status": m["status"], "distance": round(d, 3),
             "likely_duplicate": d <= DUPLICATE_DISTANCE}
            for i, m, d in zip(result["ids"][0], result["metadatas"][0], result["distances"][0])]
