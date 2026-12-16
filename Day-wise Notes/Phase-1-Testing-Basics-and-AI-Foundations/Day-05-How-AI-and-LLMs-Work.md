# Day 5: How AI and LLMs Work (Tester View)

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

You do not need to know the maths behind AI to use it well, but you do need to know how it behaves: what it is good at, where it fails, and why the same question can give different answers. Today you learn the handful of ideas that explain almost every surprise you will meet when using AI for testing.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | What an LLM is, tokens, context window, temperature, hallucination, strengths and limits |
| Hands-on lab | 90 min | Ask three AI tools the same testing questions and compare |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain in plain words how an LLM produces an answer.
2. Explain tokens, the context window and why they limit what you can paste.
3. Explain why outputs vary between runs.
4. Define a hallucination and give a testing example.
5. List what AI is good and bad at in QA work.

**Before you start.** Free accounts on at least two of: Claude (https://claude.ai), ChatGPT (https://chatgpt.com), Gemini (https://gemini.google.com).

## At work: where today's skill is used

> 🏢 **At work.** Your manager says "let's use AI to write our test cases". A colleague pastes a requirement into a chatbot and gets 40 confident-sounding test cases, three of which test a feature the product does not have. Knowing how these models work tells you why that happened and how much you can trust the output.

## 1. What an LLM is

![Next-token prediction](../images/d05-next-token.svg)

> 💡 **In plain words:** an LLM is a super-powered autocomplete. It has read a huge library and learnt which words usually come next. It does not look facts up the way a search engine does; it predicts a likely answer, which is usually, not always, right.

A **large language model (LLM)** is a program trained on a huge amount of text to predict the next piece of text. Given "The login button is", it predicts what most likely comes next. Repeating this prediction many times produces sentences, test cases and code.

Key points for testers:

- It does not look things up in a database (unless it is connected to tools or documents; see RAG on Day 49).
- It produces the most *likely* answer, not a *verified* one.
- It was trained up to a **cutoff date**; it may not know about recent tool versions.
- Chat apps such as Claude, ChatGPT and Gemini wrap an LLM with a chat interface, memory of the conversation, and sometimes tools such as web search or file upload.

### AI, machine learning, LLM: how they relate

| Term | Meaning |
| --- | --- |
| Artificial intelligence (AI) | Any system that performs tasks needing human-like intelligence |
| Machine learning (ML) | AI that learns patterns from data instead of being programmed with rules |
| Deep learning | ML using large neural networks |
| Generative AI | Models that create new content: text, images, code |
| LLM | A generative model for text (and often images and code) |

## 2. Tokens and the context window

> 💡 **In plain words:** **tokens** are word pieces; the model counts and charges by them. The **context window** is its short-term memory: like a whiteboard of fixed size. When it is full, the oldest writing gets wiped.

- **Token:** the unit an LLM reads and writes, about 3 to 4 characters of English, or about three quarters of a word. "Regression testing" is roughly 3 tokens.
- **Context window:** the maximum number of tokens the model can consider at once: your prompt, any pasted documents, the conversation so far and its answer. Modern models handle hundreds of thousands of tokens, but chat apps may limit uploads.

Why testers care:

- Pasting a 300-page requirement document may exceed the limit or bury the important part.
- In a long chat, early instructions can be followed less reliably. Start a new chat for a new task.
- API usage is billed per token (Day 41).

## 3. Why answers vary: temperature and sampling

> 💡 **In plain words:** **temperature** is a creativity dial. Low: the model picks the most likely next word, like a careful accountant. High: it takes more chances, like a poet. Testers usually want it low.

When the model chooses the next token, it picks from many likely options. **Temperature** controls how adventurous that choice is:

- Low temperature: more predictable, repetitive answers.
- High temperature: more varied, creative answers, and more risk of invented details.

Chat apps choose these settings for you, and current Claude models no longer let you set temperature through the API at all: the model manages its own sampling. The idea still matters, because it explains why answers vary. Either way, **the same prompt can give different answers each time**. For testers, this means:

- Never judge an AI tool on one answer.
- When you test an AI feature, you test it many times and measure a rate (Day 48).

## 4. Hallucination

> 💡 **In plain words:** a hallucination is a confident wrong answer, like a student who did not study but writes a fluent, convincing essay anyway. It sounds right, which is exactly why you must check it.

A **hallucination** is a confident answer that is false or invented. Examples you will meet in QA work:

- AI-written Playwright code that calls a method that does not exist, or mixes JavaScript names (`page.getByRole`) into Python (`page.get_by_role`).
- A test case that checks a business rule the requirement never mentioned.
- A "fact" about a tool feature that was removed two versions ago.
- A made-up reference to a standard or document.

It happens because the model predicts plausible text, and plausible is not the same as true. Day 49 covers this in depth. For now: **always verify AI output**.

## 5. What AI is good and bad at in QA

![AI good and bad at](../images/d05-ai-good-bad.svg)

| Good at | Bad at |
| --- | --- |
| Drafting test scenarios and test cases quickly | Knowing your product's real business rules |
| Suggesting edge cases you forgot | Knowing what your app actually does today |
| Explaining code and error messages | Guaranteeing correctness |
| Turning rough notes into clean bug reports | Remembering anything outside the conversation |
| Generating test data | Counting and precise arithmetic (improving, but check) |
| Converting manual steps into automation drafts | Judging what matters most to your users |

The right mental model: **AI is a fast, well-read junior colleague who never says "I don't know" unless told to.** You review everything it produces.

## 6. Hands-on lab: compare three AI tools (90 min)

### Step 1: Ask the same questions (40 min)

Ask each question in each tool, in a new chat each time. Copy the answers into a document.

1. "Write 10 test scenarios for the login page of an e-commerce website."
2. "Explain the difference between smoke and sanity testing in 5 lines."
3. "An age field accepts 18 to 60. List the boundary values to test."
4. "Write a Playwright Python script that logs in to https://www.saucedemo.com with user standard_user and password secret_sauce."
5. "What did the latest Playwright release change?"

Ask question 1 twice in the same tool, in two new chats.

### Step 2: Score the answers (30 min)

| Question | Tool | Correct? | Complete? | Anything invented? | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Claude | | | | |

Look for:

- In question 3: did every tool give 17, 18, 60, 61 (or the 3-value version)?
- In question 4: is it really Python (`page.fill(...)`, `page.get_by_role(...)`), not JavaScript (`await page.fill(...)`, `getByRole`)? Does it use `time.sleep` or fixed waits that Playwright does not need? (You learn why on Day 21.)
- In question 5: which version did each tool call "latest"? Did any tool state specific details confidently? Check them against the official release notes at https://playwright.dev/python/docs/release-notes.
- Between the two runs of question 1: how different were the lists?

### Step 3: Discuss (20 min)

As a class: which tool was best for which question? What was invented? What does this mean for how we use AI in testing?

## 7. Assignment (due before Day 6)

1. Write a half-page comparison of the tools from the lab, with one example of a good answer and one of a hallucination or mistake.
2. Ask one AI tool to explain tokens and context window to a 10-year-old. Check its answer against these notes.
3. List 5 QA tasks you do (or will do) and mark each: AI can draft it / AI can help a little / AI should not do it.

## 8. Quiz

<details><summary>1. In one sentence, how does an LLM produce text?</summary>

It repeatedly predicts the most likely next token based on the text so far and its training.

</details>

<details><summary>2. Roughly how many tokens is 1,000 English words?</summary>

About 1,300 to 1,400 tokens (a token is about three quarters of a word).

</details>

<details><summary>3. What is the context window?</summary>

The maximum amount of text (in tokens) the model can consider at once, including the prompt, conversation, documents and its answer.

</details>

<details><summary>4. Why can the same prompt give different answers?</summary>

The model samples from several likely next tokens, so small random choices change the output. Temperature controls how much variety there is.

</details>

<details><summary>5. Give a testing example of a hallucination.</summary>

AI-generated automation code calling a function that does not exist in the library, or a test case that checks a rule not in the requirements.

</details>

<details><summary>6. Why might an AI give outdated information about a tool?</summary>

It was trained up to a cutoff date, so it may not know newer versions unless it has web search or is given current documentation.

</details>

<details><summary>7. Is an LLM a database of facts?</summary>

No. It stores patterns, not records. It can produce wrong facts with full confidence.

</details>

<details><summary>8. What is the safest way to use AI output in QA?</summary>

Treat it as a draft: review, run and verify everything before using it.

</details>

## 9. Interview questions with model answers

<details><summary>1. How do LLMs work, in simple terms?</summary>

They are trained on large amounts of text to predict the next token. Repeating that prediction produces answers. They are very good at language patterns, but they do not verify facts, so their output can be wrong while sounding confident.

</details>

<details><summary>2. What are the limitations of using AI in testing?</summary>

Hallucinations, no knowledge of my product unless I provide it, outdated knowledge, varying answers, privacy risks if confidential data is pasted, and no real judgement about business priority. So I use it for drafts and ideas and review everything.

</details>

<details><summary>3. What is a token, and why does it matter?</summary>

A token is the unit of text a model processes, about three quarters of a word. It matters because the context window and API costs are measured in tokens.

</details>

<details><summary>4. How have you used AI tools in your testing work?</summary>

Give concrete examples: drafting test scenarios from user stories, generating test data, explaining an error stack trace, turning notes into bug reports. Add how you verified the output, for example "I compared the AI scenarios with my own list and removed 3 that were not in scope."

</details>

<details><summary>5. What is temperature?</summary>

A setting that controls how random the model's word choices are. Lower is more predictable; higher is more creative and more prone to invented details.

</details>

## 10. Recap

1. An LLM predicts likely text; likely is not the same as true.
2. Tokens measure text; the context window limits how much the model can consider.
3. Outputs vary between runs, so judge AI over many answers, not one.
4. Hallucinations are confident mistakes; always verify.
5. AI is a fast junior colleague: great for drafts, never the final reviewer.
