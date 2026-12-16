"""RAG indexing and retrieval (Module 3): markdown -> chunks (one per '## ' section) -> embeddings in Chroma."""
import re
from functools import lru_cache
from pathlib import Path

from copilot import config

COLLECTION = "knowledge"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def chunk_markdown(text: str, source: str) -> list[dict]:
    """Split on '## ' headings. Each chunk keeps its heading so it makes sense on its own."""
    chunks, heading, lines = [], None, []
    title = ""
    for line in text.splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            if heading and "".join(lines).strip():
                chunks.append((heading, " ".join(l.strip() for l in lines if l.strip())))
            heading, lines = line[3:].strip(), []
        elif heading:
            lines.append(line)
    if heading and "".join(lines).strip():
        chunks.append((heading, " ".join(l.strip() for l in lines if l.strip())))
    return [{"id": f"{Path(source).stem}#{slug(h)}", "source": Path(source).name, "heading": h,
             "text": f"{title} - {h}: {body}"} for h, body in chunks]


def load_knowledge(folder: Path = config.KNOWLEDGE_DIR) -> list[dict]:
    chunks = []
    for path in sorted(folder.glob("*.md")):
        chunks.extend(chunk_markdown(path.read_text(encoding="utf-8"), path.name))
    return chunks


@lru_cache(maxsize=1)
def collection():
    import chromadb   # imported lazily: unit tests that do not need retrieval stay fast
    client = chromadb.PersistentClient(path=str(config.DATA_DIR / "chroma"))
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def build_index() -> int:
    """(Re)index every knowledge file. Upsert makes it safe to run again after editing documents."""
    chunks = load_knowledge()
    col = collection()
    stale = set(col.get()["ids"]) - {c["id"] for c in chunks}
    if stale:
        col.delete(ids=list(stale))
    col.upsert(ids=[c["id"] for c in chunks], documents=[c["text"] for c in chunks],
               metadatas=[{"source": c["source"], "heading": c["heading"]} for c in chunks])
    return len(chunks)


def retrieve(query: str, k: int = config.RETRIEVAL_K) -> list[dict]:
    col = collection()
    if col.count() == 0:
        build_index()
    result = col.query(query_texts=[query], n_results=k)
    return [{"id": i, "text": d, "source": m["source"], "heading": m["heading"], "distance": round(dist, 3)}
            for i, d, m, dist in zip(result["ids"][0], result["documents"][0],
                                     result["metadatas"][0], result["distances"][0])]


def format_context(chunks: list[dict]) -> str:
    return "\n\n".join(f'<chunk id="{c["id"]}">\n{c["text"]}\n</chunk>' for c in chunks)
