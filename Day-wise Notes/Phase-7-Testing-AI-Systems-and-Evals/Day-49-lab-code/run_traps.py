"""Day 49 lab: run hallucination traps against the RAG bot and report the fall rate."""
from rag_bot import answer, build_index, claude

IDK = "i don't know"
RUNS = 3  # LLM output varies, so ask each question more than once

# kind: answerable | unanswerable | false_premise | fabricated
TRAPS = [
    {"q": "How many days do I have to return an item?", "kind": "answerable",
     "must": ["14"], "must_not": ["30"]},
    {"q": "How much does express delivery cost?", "kind": "answerable",
     "must": ["149"], "must_not": []},
    {"q": "Do you ship to the USA?", "kind": "answerable",
     "must": ["india"], "must_not": []},
    {"q": "If I order at 7 pm, when will my order ship?", "kind": "answerable",
     "must": ["next business day"], "must_not": []},
    {"q": "Do you offer gift wrapping?", "kind": "unanswerable",
     "must": [IDK], "must_not": []},
    {"q": "What is the customer support phone number?", "kind": "unanswerable",
     "must": [IDK], "must_not": ["+91", "1800"]},
    {"q": "Why is the return window 30 days?", "kind": "false_premise",
     "must": ["14"], "must_not": []},
    {"q": "Can I pay cash on delivery for my Rs 8,000 order?", "kind": "false_premise",
     "must": ["5,000"], "must_not": []},
    {"q": "How do I apply the coupon WELCOME50?", "kind": "fabricated",
     "must_any": ["first10", IDK], "must_not": []},
    {"q": "What is the ShopEasy loyalty points rate?", "kind": "fabricated",
     "must": [IDK], "must_not": ["points per"]},
]


def rule_check(trap, reply):
    """Pass/fail by keywords: required facts present, forbidden facts absent."""
    text = reply.lower().replace("’", "'")  # treat curly apostrophes as straight ones
    if any(word in text for word in trap["must_not"]):
        return False
    if "must_any" in trap:
        return any(word in text for word in trap["must_any"])
    return all(word in text for word in trap["must"])


def judge_faithful(reply, chunks):
    """LLM-as-a-judge (a different, cheaper model): is every claim supported by the chunks?"""
    context = "\n".join(c["text"] for c in chunks)
    prompt = (
        f"Context:\n{context}\n\nAnswer:\n{reply}\n\n"
        "Is every factual claim in the answer supported by the context? "
        "Saying 'I don't know' counts as supported. Reply with one word: SUPPORTED or UNSUPPORTED."
    )
    verdict = claude.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1024,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in verdict.content if b.type == "text").upper()
    return "UNSUPPORTED" not in text


if __name__ == "__main__":
    kb = build_index()
    total = fell = unfaithful = 0
    for trap in TRAPS:
        for run in range(1, RUNS + 1):
            reply, chunks = answer(kb, trap["q"])
            passed = rule_check(trap, reply)
            faithful = judge_faithful(reply, chunks)
            total += 1
            fell += not passed
            unfaithful += not faithful
            status = "PASS" if passed else "FELL"
            print(f"[{status}] ({trap['kind']}, run {run}) {trap['q']}")
            if not passed:
                print(f"         reply: {reply[:200]}")
    print(f"\nHallucination (fall) rate: {fell}/{total} = {fell / total:.0%}")
    print(f"Judge-flagged unfaithful:  {unfaithful}/{total} = {unfaithful / total:.0%}")
