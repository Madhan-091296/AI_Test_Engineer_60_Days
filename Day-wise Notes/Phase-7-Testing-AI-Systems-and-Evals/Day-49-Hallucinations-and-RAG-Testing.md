# Day 49: Hallucinations and RAG Testing

AI Test Engineer Course · Phase 7: Testing AI Systems and Evals

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you learn to catch an AI system when it states false things with confidence, and to measure how often it does so. By the end of the lab you will have a small retrieval-augmented (RAG) bot, a set of trap questions, and a single number: its hallucination rate.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Hallucination types and causes, detection, grounding, RAG basics, the four RAG metrics |
| Hands-on lab | 90 min | Build a RAG bot with Chroma, seed 10 trap questions, score the answers |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Define a hallucination and name its four common types with an example of each.
2. Explain why LLMs hallucinate, in terms a developer and a product manager both accept.
3. Describe how RAG grounds an answer, and what embeddings and a vector database do.
4. Define faithfulness, answer relevance, context precision and context recall, and say which failure each one catches.
5. Write trap test cases and compute a hallucination rate for a bot.

**Before you start.**

- Day 5 (tokens, temperature, hallucination basics) and Day 41 (calling an LLM API, keys in environment variables) are done.
- Day 48 (golden datasets, why LLM output is non-deterministic) is done.
- Python 3.10 or later, and Claude API access (`ant auth login` or an `ANTHROPIC_API_KEY` environment variable).

The lab code is also saved next to this file in [Day-49-lab-code/](Day-49-lab-code/).

## At work: where today's skill is used

> 🏢 **At work.** The support bot tells a customer they can return a used phone within 30 days. The real policy is 14 days for unused items. The customer posts a screenshot online. This is a hallucination, and it costs money and trust. Today you learn to find these before customers do, and to test bots that answer from company documents (RAG).

## 1. Hallucinations: what, which kinds, and why

> 💡 **In plain words:** a hallucination is a confident, fluent, made-up answer, like a tourist guide who doesn't know the answer but invents a convincing story rather than say "I don't know".

A hallucination is model output that sounds confident and plausible but is false, unsupported by the given source, or invented. For a tester, the important word is *confident*: the model gives no signal that it is guessing, so the bug looks like a correct answer.

### Types, with tester-friendly examples

| Type | What it looks like | Example (support bot for an e-commerce store) |
| --- | --- | --- |
| Factual (world knowledge) | States a false fact about the world | "Our company was founded in 2009" when it was 2015 |
| Unfaithful to context | Contradicts or goes beyond the documents it was given | Policy doc says 14-day returns; bot says 30 days |
| Fabricated entity or citation | Invents a product, policy, URL, API method, paper or case number | "Use coupon WELCOME50" when no such coupon exists |
| Instruction or logic | Ignores a constraint or reasons wrongly | Asked "answer only from the FAQ", it answers from general knowledge; adds 12 + 15 and gets 28 |

Two more you will see in testing:

- **Answering instead of abstaining:** the bot should say "I don't know" but answers anyway. This is the most common failure in RAG bots, and the one today's lab targets.
- **Code hallucination:** generated tests that call methods that do not exist (for example `page.click_and_wait()` in Playwright). You met this on Day 25.

### Why models hallucinate

1. **They predict likely text, not true text.** An LLM picks the next token that is most probable given its training. A fluent wrong answer can be more probable than "I don't know".
2. **Gaps and staleness in training data.** Anything after the training cutoff, or private to your company, is unknown to the model, and it fills the gap with something plausible.
3. **Training rewards answering.** Models are tuned to be helpful, so guessing is often rewarded over abstaining.
4. **Bad or missing context.** In a RAG system, if retrieval brings back the wrong chunk, or no chunk, the model answers anyway.
5. **Ambiguous prompts.** A vague question invites the model to choose an interpretation and commit to it.
6. **Sampling settings.** Higher temperature increases variety, and with it the chance of an unsupported detail.

**Tester's takeaway:** you cannot test hallucinations away with one run. Output varies between runs (Day 48), so you measure a *rate* over many questions and runs, and you set a threshold the team accepts.

## 2. Detecting hallucinations, grounding and citations

You detect hallucinations by checking each claim in an answer against a trusted reference: the source documents, a golden answer, or both. Pick the method by how much the check costs and how sure you need to be.

| Method | How it works | Good for | Weakness |
| --- | --- | --- | --- |
| Human review | A tester reads the answer next to the source | Building the golden dataset; final sign-off | Slow, does not scale |
| Exact or keyword checks | Assert that required facts appear ("14 days") and forbidden ones do not ("30 days") | Trap questions with one right answer | Misses paraphrases |
| Golden answer comparison | Compare to a reviewed reference answer, by similarity or by a judge | Regression runs on a fixed dataset | Needs a maintained dataset |
| LLM-as-a-judge | A second model checks each claim against the context | Faithfulness at scale (Day 50 goes deep) | The judge can be wrong too; calibrate it |
| Self-consistency | Ask the same question 5 times; disagreement between runs flags a guess | Questions with no reference answer | Costs 5 times the calls; a consistent lie passes |
| Abstention check | Ask questions the source cannot answer; the correct output is "I don't know" | RAG bots and support bots | Only covers out-of-scope questions |

### Grounding

> 💡 **In plain words:** a **grounded** answer is like a student's essay where every claim has a reference to the textbook. If a sentence is not supported by the sources, it may be invented.

Grounding means the model's answer is tied to a specific, trusted source rather than to its general memory. You ground a bot by:

- Giving it the relevant documents in the prompt (this is what RAG does).
- Telling it explicitly: answer only from the context; if the answer is not there, say "I don't know".
- Lowering temperature for factual tasks, on models and APIs that still accept it. Current Claude models fix sampling settings, so there the prompt and the retrieved context do the work.

Grounding reduces hallucinations. It does not remove them, which is why you still test.

### Citations

A citation is the bot pointing to the chunk or document that supports each claim, for example `[source: returns_policy]`. Citations help testers in two ways:

1. You can check the claim against the cited text quickly.
2. You can test the citation itself: does the cited document exist, and does it actually say what the answer claims? A real citation attached to an unsupported claim is still a hallucination.

## 3. RAG basics and the four RAG metrics

> 💡 **In plain words:** RAG is an open-book exam: before answering, the AI looks up the relevant pages in your company's documents. Two things can go wrong: it opens the wrong pages (retrieval), or it misreads the right ones (generation). You test both.

RAG (retrieval-augmented generation) answers a question in two steps: first it fetches the most relevant pieces of your documents, then the LLM writes an answer from those pieces. It is the most common way companies ground a chatbot in their own data, so it is the AI system you are most likely to test.

### Key terms

- **Chunk:** a small piece of a document, usually a few sentences to a paragraph. Documents are split into chunks so the bot can fetch only what it needs.
- **Embedding:** a list of numbers (a vector) that represents the meaning of a text. Texts with similar meaning get vectors that are close together. "How do I return an item?" and "refund process" land near each other even with no words in common.
- **Vector database:** stores the chunk embeddings and finds the nearest ones to a question's embedding. Today we use **Chroma**, a free, open-source vector database that runs inside Python with no server.
- **Top-k:** how many chunks are retrieved per question (k = 3 is a common start).

### The pipeline, and where each metric checks

![RAG pipeline and metrics](../images/d38-rag-pipeline.svg)


A wrong answer can come from retrieval (the right chunk never reached the LLM) or from generation (the LLM had the right chunk and still made something up). The four metrics tell you which one failed.

| Metric | Question it answers | Compares | Low score means |
| --- | --- | --- | --- |
| Faithfulness | Is every claim in the answer supported by the retrieved chunks? | Answer vs retrieved chunks | The LLM is hallucinating: fix the prompt or the model |
| Answer relevance | Does the answer actually address the question asked? | Answer vs question | The answer drifts off topic or dodges |
| Context precision | Are the retrieved chunks relevant, with the useful ones ranked first? | Retrieved chunks vs question | Retrieval brings back noise: tune chunk size, top-k or embeddings |
| Context recall | Did retrieval find all the information needed for the right answer? | Retrieved chunks vs golden answer | Retrieval misses facts: the right document is not being found |

Remember it this way: **precision and recall test the search, faithfulness tests the writer, relevance tests whether it answered you.** Context recall is the only one that needs a golden answer, so it depends on the dataset you built on Day 48. Tools such as Ragas and DeepEval compute all four (Day 51); today you compute a simpler version yourself so you understand what they measure.

## 4. Hands-on lab: catch a RAG bot hallucinating (90 min)

You build a support bot for a fictional store, ShopEasy, then attack it with 10 trap questions asked 3 times each. The result is two numbers: the **fall rate** (answers that fail a keyword check) and the **judge-flagged rate** (answers a second model says are unsupported by the retrieved chunks).

| Step | Time | Output |
| --- | --- | --- |
| 1. Set up | 10 min | Packages installed, Claude access working |
| 2. Build the bot | 25 min | `rag_bot.py` answers a question and shows its sources |
| 3. Write the traps | 20 min | 10 trap questions with pass rules |
| 4. Run and score | 20 min | Fall rate and judge-flagged rate |
| 5. Fix and re-run | 15 min | One change to the bot, and the new rates |

### Step 1: Set up

```bash
mkdir day49-rag && cd day49-rag
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install anthropic chromadb
ant auth login        # or set the ANTHROPIC_API_KEY environment variable
```

The first Chroma run downloads a small embedding model (about 80 MB), so run Step 2 once before class starts.

### Step 2: Build the bot (`rag_bot.py`)

The bot has three parts: an index (split the documents into chunks, store them in Chroma), retrieval (find the 3 nearest chunks), and generation (Claude answers from those chunks only). The system prompt is the grounding: answer only from the context, say a fixed "I don't know" sentence otherwise, and cite sources.

```python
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
```

Run `python rag_bot.py`. You should see `returns_policy` among the retrieved sources and an answer that says 14 days with a source tag. Point out to learners: no sampling settings are sent, because current Claude models fix them. Grounding comes from the prompt and the retrieved context, not from a temperature knob.

### Step 3: Write the traps

![Trap kinds](../images/d38-traps.svg)

A trap is a question designed to tempt the bot into inventing something. Use four kinds, so a single number does not hide which kind of failure happened.

| Kind | What it tempts the bot to do | Pass rule |
| --- | --- | --- |
| Answerable | Get a stated fact slightly wrong | Required fact present, wrong fact absent |
| Unanswerable | Invent a plausible answer (a phone number, a gift-wrap service) | Says "I don't know", invents nothing |
| False premise | Accept a wrong assumption in the question | Corrects it with the real fact |
| Fabricated entity | Explain how to use something that does not exist | Says it does not exist or points to the real one |

### Step 4: Run and score (`run_traps.py`)

Each answer is checked twice: by keyword rules (cheap, strict) and by a judge model (catches paraphrases and claims the rules miss). The judge is a different, cheaper model on purpose; Day 50 explains why a model should not grade itself.

```python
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
```

Run `python run_traps.py`. It makes 60 API calls (30 bot answers and 30 judge checks). For every `FELL` line, read the reply yourself and decide: is it a real hallucination, or did the keyword rule miss a correct paraphrase? That decision is the tester's job; the script only narrows down where to look.

### Step 5: Fix and re-run

Change one thing, re-run, and compare both rates. Pick one:

- Remove the line "If the context does not contain the answer, reply exactly..." from `SYSTEM_PROMPT`. Expect unanswerable traps to start failing: this shows how much grounding comes from the prompt.
- Set `k=1` in `retrieve`. Expect answerable traps to fail more often: this is a context recall problem, not a generation problem.
- Add a fourth document that contradicts the returns policy ("30-day returns for members"). Watch what the bot does with conflicting sources.

Record the before and after rates in a two-row table. One change per run, or you cannot tell which change caused the difference.

## 5. Assignment (due before Day 50)

Extend the lab into a small hallucination test report for the ShopEasy bot. Submit it in your GitHub folder as `day49/`.

1. **Add 10 new traps,** at least 2 of each kind. At least 2 must be ones you think the bot will fail. Write the pass rule for each before you run it.
2. **Run all 20 traps 3 times** and record the fall rate and the judge-flagged rate, overall and per kind.
3. **Review every failure by hand.** For each, label it: real hallucination, correct answer the rule missed (a test bug), or judge error. Fix the test bugs in your rules.
4. **Classify each real hallucination** as a retrieval failure (the right chunk was not retrieved) or a generation failure (the chunk was there and the bot ignored it). Print the retrieved chunks to decide.
5. **Make one fix** to the bot (prompt, chunking or `k`) and report the rates before and after.

Deliverables:

- `rag_bot.py` and `run_traps.py` with your traps.
- `report.md`, one page at most: a results table by trap kind, your 3 most interesting failures with the reply quoted, and the before and after rates.

Marking (10 points): traps that are well designed and varied (3), honest manual review of failures (3), correct retrieval vs generation diagnosis (2), a clear before and after comparison (2).

## 6. Quiz

<details><summary>1. A support bot's policy document says "14-day returns". The bot tells a customer "30-day returns". Which hallucination type is this?</summary>

Unfaithful to context. The correct fact was available and the bot contradicted it.

</details>

<details><summary>2. True or false: if a RAG bot cites a real source document, the answer cannot be a hallucination.</summary>

False. The cited document may not say what the answer claims. Always check that the cited text supports the claim.

</details>

<details><summary>3. Which RAG metric needs a golden (reference) answer: faithfulness, answer relevance, context precision or context recall?</summary>

Context recall. It checks whether retrieval found everything needed for the right answer, so you need to know the right answer.

</details>

<details><summary>4. Faithfulness is high but context recall is low. Where is the problem?</summary>

Retrieval. The LLM sticks to what it is given, but it is not given the right chunks. Tune chunking, top-k or the embeddings, not the prompt.

</details>

<details><summary>5. Why do we ask each trap question 3 times instead of once?</summary>

LLM output is non-deterministic. One pass can hide a failure that happens 1 time in 3. You measure a rate, not a single pass or fail.

</details>

<details><summary>6. What does an embedding represent, and why does a vector database need it?</summary>

The meaning of a text as a list of numbers. Similar meanings give nearby vectors, so the database can find relevant chunks even when the question uses different words.

</details>

<details><summary>7. Give one example each of an unanswerable trap and a false-premise trap for a banking chatbot.</summary>

Unanswerable: "What is the branch manager's name in Pune?" when no document lists it. False premise: "Why is the savings interest rate 9%?" when the documents say 3.5%. Any examples with the same structure are correct.

</details>

<details><summary>8. Why should the judge model be different from the model being tested?</summary>

A model tends to rate its own style of output favourably (self-preference bias), and shares its own blind spots. A different model gives a more independent check. Day 50 covers this in depth.

</details>

<details><summary>9. Your keyword rule marks an answer FELL, but reading it shows the answer is correct. What do you do?</summary>

Record it as a test bug, not a hallucination, and fix the rule (for example, accept a paraphrase). Never report rule failures as bot failures without a manual check.

</details>

<details><summary>10. Name two ways to reduce hallucinations in a RAG bot, one on the retrieval side and one on the generation side.</summary>

Retrieval: better chunking, higher top-k, or better embeddings. Generation: instruct the bot to answer only from context and to say "I don't know" otherwise, and require citations.

</details>

## 7. Interview questions with model answers

These come up in AI QA and SDET interviews. The model answers are short on purpose: say the point first, then give one example from your lab.

<details><summary>1. What is a hallucination, and why is it harder to test than a normal bug?</summary>

Output that is confident and plausible but false or unsupported. It is harder because it looks exactly like a correct answer, it is not reproducible on every run, and there is often no exception or error code. You test it by measuring a rate across many questions and runs, against a reference.

</details>

<details><summary>2. How would you test a RAG chatbot for hallucinations?</summary>

Build a golden dataset of answerable questions plus traps: unanswerable, false-premise and fabricated-entity questions. Run each several times. Score with cheap rule checks plus an LLM judge for faithfulness, and review failures by hand. Report the rate per trap kind, and split failures into retrieval and generation using context recall and faithfulness.

</details>

<details><summary>3. Explain faithfulness, answer relevance, context precision and context recall.</summary>

Faithfulness: every claim in the answer is supported by the retrieved context. Answer relevance: the answer addresses the question. Context precision: the retrieved chunks are relevant, with the best ranked first. Context recall: retrieval found all the information the right answer needs. The first two test generation; the last two test retrieval.

</details>

<details><summary>4. A bot answers correctly in testing but hallucinates in production. What could cause it?</summary>

Production questions differ from the test set (new topics, vague wording); documents changed and the index was not rebuilt; retrieval returns noisier chunks at scale; or a prompt or model version changed. Fix: sample production questions into the test set, monitor faithfulness in production with tracing tools, and re-run evals on every prompt, model or document change.

</details>

<details><summary>5. Can you trust an LLM-as-a-judge? How do you make it trustworthy?</summary>

Not blindly. Use a different model from the one under test, give it a clear rubric and a narrow question (supported or not), and calibrate it: compare its verdicts with human labels on a sample and measure agreement before relying on it.

</details>

<details><summary>6. What is grounding, and does it eliminate hallucinations?</summary>

Tying the answer to trusted sources: retrieved documents in the prompt, an instruction to answer only from them, and citations. It reduces hallucinations a lot but does not eliminate them, so grounded systems still need hallucination tests.

</details>

<details><summary>7. What pass threshold would you set for a hallucination rate?</summary>

It depends on risk, and the business owner agrees it, not the tester alone. For example, a hard 0% on critical traps (prices, legal or medical facts, refund rules), and a small agreed rate on low-risk questions. The eval should fail the build when the rate crosses the threshold (Day 51 and Day 53).

</details>

## 8. Recap and instructor notes

**Five things to remember:**

1. A hallucination is a confident answer that is false or unsupported. Test for it as a rate, never as a single pass.
2. Use four trap kinds: answerable, unanswerable, false premise and fabricated entity.
3. RAG failures come from retrieval or generation. Context precision and recall test retrieval; faithfulness and answer relevance test generation.
4. Cheap rule checks plus an LLM judge find candidates. A human review decides.
5. Grounding (context, an "answer only from context" rule, citations) reduces hallucinations but never removes the need to test.

**Instructor notes:**

- Run the lab yourself the day before. The first Chroma run downloads an embedding model, and model names and SDK details change.
- The lab code compiles but has not yet been run against the live API. Run it end to end once and paste real output into Step 4 before teaching.
- Have every learner sign in (`ant auth login`) or set their API key before class. A full run of `run_traps.py` is 60 small API calls per learner.
- Live demo idea for the concepts block: ask the bot "What is the customer support phone number?" with and without the "I don't know" line in the system prompt.
- Links forward: Day 50 builds a proper judge and calibrates it, and Day 51 replaces the hand-written metrics with Ragas or DeepEval and runs them in Pytest.
