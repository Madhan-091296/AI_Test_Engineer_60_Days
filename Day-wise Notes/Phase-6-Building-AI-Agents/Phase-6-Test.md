# Phase 6 Test (Days 41 to 47)

AI Test Engineer Course · Phase 6: Building AI Agents · used after [Day 47](Day-47-Amazon-Bedrock-and-Bedrock-Agents.md)

**20 questions, 30 minutes, 1 mark each.** Write your answers first, then open the answer key. Pass mark: 14 of 20.

## Questions

**LLM APIs (Day 41)**

1. Where should an API key live, and where must it never be?
2. The Messages API is stateless. What does that mean for a multi-turn conversation?
3. Why ask for structured output (a schema) instead of free text when generating test cases?
4. In tool calling, who runs the tool: the model or your code?
5. Your call returns HTTP 429. What happened, and what should the code do?

**Agents and tools (Day 42)**

6. Name the three steps of the agent loop.
7. Why must every agent have a step limit?
8. A tool raises a Python exception when the model sends a bad argument. Why is that a poor design, and what should it do instead?
9. A tool that changes data has a `confirm` flag set by the model. Why is that not enough on its own?

**MCP and browser agents (Days 43 and 44)**

10. What problem does MCP solve?
11. A refused MCP tool call comes back with `isError: false`. Why is that a problem?
12. In a plain-English test runner, why is "the agent did not reach a verdict" reported as *error*, never *pass*?
13. What is the main danger of a self-healing locator, and one way to reduce it?
14. Playwright's healer agent changed a test's expected text and the test now passes. What do you check?

**Multi-agent and frameworks (Days 45 and 46)**

15. In the Day 45 pipeline, why is the executor plain code rather than an LLM?
16. Why did the corrected `TestPlan` keep each reason inside the same object as its test id?
17. What does `|` do in LangChain (LCEL)?
18. Why does LangGraph's `interrupt()` need a checkpointer and a thread id?

**Bedrock (Day 47)**

19. What is the difference between RETURN_CONTROL and a Lambda executor in a Bedrock Agent?
20. How can you catch a wrong field name in a Bedrock request without calling AWS?

<details><summary>Answer key (open after you finish)</summary>

1. In an environment variable, an ignored `.env` file, a secrets manager or a sign-in such as `ant auth login`; never in code, notebooks, shared config or Git.
2. Each request is independent: you send the whole conversation history every time.
3. The reply comes back in fixed fields that code can read and save (Excel, a database) without fragile text parsing.
4. Your code. The model only asks for a call with arguments; your program decides whether to run it and returns the result.
5. A rate limit was exceeded. Slow down and retry later (the SDK already retries a couple of times); do not hammer the API in a loop.
6. Decide (plan), act (call a tool), observe (read the result); repeat until done.
7. Without one, a confused agent can loop forever, spending time and money.
8. An exception ends the agent loop. Return an error result with a clear, field-level message so the model can correct its call.
9. The model can set it by mistake or because of a prompt injection. The host program must ask a human before a confirmed, state-changing call runs.
10. It standardises how AI clients connect to tools and data, so one server works with every MCP-capable client.
11. The client treats the call as a success and may continue as if the action happened. Raise `ToolError` so it is flagged as an error.
12. Otherwise a crashed or confused agent produces passing tests: a false pass.
13. It can heal to the wrong element and hide a real bug. Verify the new locator matches exactly one element, compare its label with the description, log every heal and report "passed with heal" as a warning.
14. Whether the app's behaviour is correct. If the old text was right, the healer has hidden a product bug: revert, mark the test `test.fixme()` and report the bug.
15. Running tests needs no judgement: plain code is deterministic, fast and free.
16. With two parallel lists, removing an invented test shifted the reasons, so the approval screen showed each test with another test's reason. Values that belong together must travel together.
17. It chains runnables: the output of the left part becomes the input of the right part.
18. The state at the pause is saved under that thread id, so the run can resume later from the same point with `Command(resume=...)`.
19. RETURN_CONTROL hands the requested action to your application to run and send back; a Lambda executor runs it in AWS.
20. Validate the request parameters against AWS's own API model with botocore's `ParamValidator` in an offline test.

</details>
