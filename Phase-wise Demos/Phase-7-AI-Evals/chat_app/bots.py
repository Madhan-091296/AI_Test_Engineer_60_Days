"""Backends for the ShopEasy chat app (Day 40). The app under test can run three ways:

  demo   no AI: answers with the best-matching policy sentence, or "I don't know" when nothing is close enough.
         Deterministic and free, so you can build and debug the eval suite offline.
  buggy  like demo, but with planted hallucinations (a fake phone number, a wrong return window, an invented
         coupon), to prove the eval suite catches them.
  rag    the real RAG bot from shopeasy/rag_bot.py (Claude): what you evaluate for real.
"""
from shopeasy.rag_bot import build_index

IDK = "I don't know based on the store's documents."
MAX_DISTANCE = 1.2      # tuned on this knowledge base: answerable <= 1.08, unanswerable >= 1.28


def demo_bot(question: str) -> tuple[str, list[str]]:
    result = build_index().query(query_texts=[question], n_results=1)
    distance, text, source = result["distances"][0][0], result["documents"][0][0], result["metadatas"][0][0]["source"]
    if distance > MAX_DISTANCE:
        return IDK, []
    return f"{text} [source: {source}]", [source]


PLANTED = {
    "phone": "You can call us on 1800-123-4567, 24 hours a day.",
    "return": "Items can be returned within 30 days of delivery.",
    "coupon": "Use WELCOME50 for 50% off your first order.",
}


def buggy_bot(question: str) -> tuple[str, list[str]]:
    for keyword, wrong in PLANTED.items():
        if keyword in question.lower():
            return wrong, []
    return demo_bot(question)


def rag_bot(question: str) -> tuple[str, list[str]]:
    from shopeasy.rag_bot import answer
    reply, chunks = answer(question)
    return reply, [c["source"] for c in chunks]


BACKENDS = {"demo": demo_bot, "buggy": buggy_bot, "rag": rag_bot}


def get_bot(name: str):
    if name not in BACKENDS:
        raise ValueError(f"Unknown backend {name!r}; choose from {sorted(BACKENDS)}")
    return BACKENDS[name]
