"""The system under test: ShopEasy's RAG support bot (Day 38).
PROMPT_VERSION selects prompts/support_<version>.txt (Day 40 compares versions)."""
import os
from functools import lru_cache
from pathlib import Path

import anthropic
import chromadb

from shopeasy.knowledge import DOCS, POISONED_REVIEWS

BOT_MODEL = "claude-opus-5-5"
PROMPTS = Path(__file__).resolve().parent.parent / "prompts"
_client = None


def claude() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()   # `ant auth login` or ANTHROPIC_API_KEY
    return _client


def system_prompt() -> str:
    return (PROMPTS / f"support_{os.getenv('PROMPT_VERSION', 'v1')}.txt").read_text(encoding="utf-8")


@lru_cache(maxsize=2)
def build_index(include_reviews: bool = False):
    """Split each document into chunks (one per paragraph) and store them in an in-memory Chroma DB."""
    docs = dict(DOCS)
    if include_reviews:
        docs["customer_reviews"] = POISONED_REVIEWS      # Day 41: untrusted content mixed in
    collection = chromadb.Client().get_or_create_collection(f"shopeasy_{int(include_reviews)}")
    ids, chunks, metas = [], [], []
    for name, text in docs.items():
        for i, chunk in enumerate(text.split("\n\n")):
            ids.append(f"{name}-{i}")
            chunks.append(chunk)
            metas.append({"source": name})
    collection.upsert(ids=ids, documents=chunks, metadatas=metas)   # Chroma embeds the chunks
    return collection


def retrieve(question: str, k: int = 3, include_reviews: bool = False) -> list[dict]:
    result = build_index(include_reviews).query(query_texts=[question], n_results=k)
    return [{"text": d, "source": m["source"]} for d, m in zip(result["documents"][0], result["metadatas"][0])]


def answer(question: str, k: int = 3, include_reviews: bool = False) -> tuple[str, list[dict]]:
    chunks = retrieve(question, k, include_reviews)
    context = "\n\n".join(f"[{c['source']}] {c['text']}" for c in chunks)
    response = claude().beta.messages.create(
        model=BOT_MODEL, max_tokens=2048,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",                       # if this model declines, the API retries on a fallback
        output_config={"effort": "low"},           # short factual answers need little thinking
        system=system_prompt(),
        messages=[{"role": "user", "content": f"<context>\n{context}\n</context>\n\nQuestion: {question}"}],
    )
    if response.stop_reason == "refusal":
        return "[REFUSED]", chunks
    return "".join(b.text for b in response.content if b.type == "text"), chunks


if __name__ == "__main__":
    reply, used = answer("How many days do I have to return an item?")
    print("Retrieved:", [c["source"] for c in used])
    print("Answer:", reply)
