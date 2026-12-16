# Interview Prep for Product Companies

AI Test Engineer Course · Career track (start alongside Phase 3, finish after Day 45)

The 60 days teach you to do the job. Product companies also test things the course does not drill every day: coding under time pressure, testing a large system you have never seen, the computer science behind the bugs you find, and how you talk about your own work. This folder covers those four rounds.

| Folder | Round it prepares you for | What is inside |
| --- | --- | --- |
| [coding/](coding/README.md) | Online assessment and live coding (DSA) | 41 problems in 7 patterns, Python solutions with complexity, 110 tests |
| [test-design/](test-design/README.md) | "How would you test X?" for a large system | A 7-step method and 12 worked rounds, from a URL shortener to an LLM chatbot |
| [cs-fundamentals/](cs-fundamentals/README.md) | Technical depth: networking, databases, concurrency, Python | Notes with interview questions, plus 11 runnable SQL questions with tests |
| [behavioural/](behavioural/README.md) | Hiring manager and values rounds | STAR method, a story bank, 15 questions with model answers, questions to ask |

The other rounds you will meet are covered in the course itself:

| Round | Where in the course |
| --- | --- |
| Automation framework design and code review | Days 20-25; Phase 3 and 4 demos |
| API testing | Days 26-27; Phase 5 demo |
| Testing AI systems (hallucination, evals, red teaming) | Days 37-41; Phase 7 demo |
| Agents, MCP, tool design | Days 31-36; Phase 6 demo |
| Portfolio walkthrough | Day 45 and the [AI QA Copilot](../AI-QA-Copilot-Project/README.md) |

## What a product-company loop looks like

Most loops for QA, SDET and AI test engineering roles have four to six rounds. Names differ; the content is very similar.

| Round | Typical length | What they score |
| --- | --- | --- |
| Online assessment | 60-90 min | 2-3 coding problems, sometimes SQL or MCQs; correctness on hidden tests |
| Live coding | 45-60 min | Talking through an approach, clean code, testing your own code, complexity |
| Test design (system scale) | 45-60 min | Structured thinking, risk-based prioritisation, breadth across layers and non-functional areas |
| Automation / framework design | 45-60 min | Architecture, flakiness, CI, reporting, trade-offs |
| Technical depth | 45 min | HTTP, databases, caching, concurrency, Python; often mixed into other rounds |
| Behavioural / hiring manager | 45 min | Ownership, impact, conflict, learning; evidence from your own stories |

## The 8-week plan

About 8-10 hours a week. Start in parallel with Phase 3 (Python) of the course, or run it after Day 45.

| Week | Coding (4-5 h) | Other rounds (3-4 h) | Checkpoint |
| --- | --- | --- | --- |
| 1 | Pattern 1: arrays and hashing. Big-O basics | CS: how the web works (HTTP, DNS, TLS) | Explain two_sum's O(n) solution and its edge cases out loud |
| 2 | Pattern 2: two pointers, sliding window | Test design: the 7-step method; rounds 1-2 | A full 45-minute "test a URL shortener" answer, recorded |
| 3 | Pattern 3: stacks, binary search | CS: databases, SQL practice questions 1-6 | All SQL questions 1-6 without looking |
| 4 | Pattern 4: linked lists, trees | Test design rounds 3-5; behavioural: write 6 STAR stories | First mock interview (coding + test design) |
| 5 | Pattern 5: graphs (BFS, DFS, topological sort) | CS: caching, queues, distributed systems | SQL questions 7-11 |
| 6 | Pattern 6: DP, intervals, heaps | Test design rounds 6-9, including the AI rounds | Second mock interview, with a timer |
| 7 | Pattern 7: tester problems; redo every problem you failed | CS: concurrency and Python depth; behavioural answers out loud | Third mock: full loop of four rounds in one day |
| 8 | Timed practice: two problems in 60 minutes, three times | Rounds 10-12; polish your portfolio walkthrough | Apply; keep one problem a day going |

## How to practise so it sticks

1. **Solve before reading.** Cover the solution, give yourself 25 minutes, then compare. Write down the pattern you missed.
2. **Say it out loud.** Interviewers score your thinking. Practise explaining: problem in your words, examples, brute force, better approach, complexity, code, tests.
3. **Test your own code like a tester.** Before running anything, list the edge cases: empty, one item, duplicates, negatives, very large, no answer. This is where QA candidates can stand out in a coding round.
4. **Spaced repetition.** Redo each problem after 3 days and again after 10 days.
5. **Mock interviews.** Pair with a classmate: one interviews, one answers, swap. Use the rubric below.

## Mock interview rubric

Score each from 1 (weak) to 4 (strong). A hire usually needs mostly 3s with no 1s.

| Area | 1 | 4 |
| --- | --- | --- |
| Clarifying | Starts coding or listing tests immediately | Asks about scope, users, scale and constraints first |
| Structure | Random list of ideas | Clear framework, covers layers in order, prioritises by risk |
| Technical correctness | Wrong or incomplete | Correct, with complexity and trade-offs explained |
| Testing mindset | Happy path only | Edge cases, failure modes, non-functional areas, observability |
| Communication | Silent or rambling | Thinks aloud, checks in with the interviewer, summarises |
| Evidence (behavioural) | Generic "we did" answers | Specific "I did", with numbers and what was learnt |

## Run the code

```bash
cd Interview-Prep
pip install pytest
cd coding && pytest -q                                          # 110 tests
cd ../cs-fundamentals && python sql_practice.py && pytest -q -p no:cacheprovider   # 12 tests
```
