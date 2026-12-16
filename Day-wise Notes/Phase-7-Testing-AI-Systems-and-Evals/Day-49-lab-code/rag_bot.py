"""Day 49 lab: a small RAG support bot for the fictional store ShopEasy."""
import anthropic
import chromadb

DOCS = {
    "returns_policy": (
        "Items can be returned within 14 days of delivery.\n\n"
        "Returned items must be unused and in their original packaging. "
        "Items marked Final Sale cannot be returned.\n\n"
        "Refunds go to the original payment method within 5 to 7 business days."
    ),
    "shipping_policy": (
        "Standard delivery takes 3 to 5 business days and is free.\n\n"
        "Express delivery takes 1 to 2 business days and costs Rs 149.\n\n"
        "We ship only within India. Orders placed after 6 pm ship the next business day."
    ),
    "payments_and_support": (
        "We accept UPI, credit cards, debit cards and net banking. "
        "Cash on delivery is available only for orders under Rs 5,000.\n\n"
        "The only active coupon is FIRST10: 10 percent off your first order, "
        "with a maximum discount of Rs 200.\n\n"
        "Customer support is available 9 am to 9 pm, Monday to Saturday, "
        "by email at support@shopeasy.example."
    ),
}

SYSTEM_PROMPT = (
    "You are the ShopEasy support assistant. Answer ONLY from the context "
    "provided in the user message. If the context does not contain the answer, "
    "reply exactly: I don't know based on the store's documents. "
    "If the question assumes something the context contradicts, correct it. "
    "End every answer with the source names you used, like [source: returns_policy]."
)

claude = anthropic.Anthropic()  # uses `ant auth login` or ANTHROPIC_API_KEY
db = chromadb.Client()  # in-memory: rebuilt every run, nothing to clean up


def build_index():
    """Split each document into chunks (one per paragraph) and store them in Chroma."""
    collection = db.get_or_create_collection("shopeasy")
    ids, chunks, metas = [], [], []
    for name, text in DOCS.items():
        for i, chunk in enumerate(text.split("\n\n")):
            ids.append(f"{name}-{i}")
            chunks.append(chunk)
            metas.append({"source": name})
    collection.add(ids=ids, documents=chunks, metadatas=metas)  # Chroma embeds them for us
    return collection


def retrieve(collection, question, k=3):
    """Return the k chunks whose embeddings are closest to the question's."""
    result = collection.query(query_texts=[question], n_results=k)
    return [
        {"text": doc, "source": meta["source"]}
        for doc, meta in zip(result["documents"][0], result["metadatas"][0])
    ]


def ask_claude(system, prompt, model="claude-opus-5-5"):
    """One call to Claude; returns the answer text."""
    response = claude.beta.messages.create(
        model=model,
        max_tokens=2048,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # if this model declines, the API retries on a fallback model
        output_config={"effort": "low"},  # short factual answers need little thinking
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        return "[REFUSED]"
    return "".join(block.text for block in response.content if block.type == "text")


def answer(collection, question):
    """The RAG bot: retrieve, then generate from the retrieved chunks only."""
    chunks = retrieve(collection, question)
    context = "\n\n".join(f"[{c['source']}] {c['text']}" for c in chunks)
    prompt = f"Context:\n{context}\n\nQuestion: {question}"
    return ask_claude(SYSTEM_PROMPT, prompt), chunks


if __name__ == "__main__":
    kb = build_index()
    reply, used = answer(kb, "How many days do I have to return an item?")
    print("Retrieved:", [c["source"] for c in used])
    print("Answer:", reply)
