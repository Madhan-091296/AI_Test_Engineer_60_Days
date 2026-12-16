# AI QA Copilot

A real, working AI application for software testing, and a hands-on course project that teaches **every major AI engineering skill** by building and testing it: LLM APIs (Claude API and Amazon Bedrock), prompt engineering, structured output, RAG, embeddings and vector search, AI code generation, agents and tool calling, MCP (tested with the MCP Inspector), multi-step pipelines with human approval (plain Python and LangGraph), guardrails and prompt-injection defence, observability and cost, evals with LLM judges, red teaming, a web UI, and CI with an eval gate.

The copilot helps a QA team test the Sauce Demo store (https://www.saucedemo.com):

| Feature | What it does | AI skills |
| --- | --- | --- |
| Ask the docs | Answers questions from requirements, policies and QA process, with citations; says "I don't know" otherwise | RAG, embeddings, Chroma, grounding, citation checks |
| Analyse requirement | Finds ambiguities, missing scenarios and blocking questions | Prompt engineering, structured output |
| Generate test cases | Writes test cases from a requirement + retrieved rules; exports Excel and Gherkin | Structured output, RAG |
| Explore any app | Opens the live application, logs in and records the real elements on each page (and hidden states such as error messages) into an app profile | Browser automation, no AI |
| Automate | Writes Playwright code from a test case using the app profile's real locators, checks it for unsafe or useless code, runs it for real, keeps only passing tests | Code generation, sandboxing, verification loop |
| Plain-English agent | Executes English test steps in a real browser and gives a verdict | Agents, tool calling, guardrails, stop conditions |
| Bug triage | Drafts bug reports from failure logs (personal data masked) and finds duplicate bugs | Structured output, PII masking, semantic search |
| Pipeline | Requirement → questions → test cases → human picks → automation → bug drafts | Multi-step orchestration, human in the loop |
| LangGraph pipeline | The same pipeline as a LangGraph graph with saved state and two human interrupts | LangGraph, checkpointers, `interrupt()` |
| Run on Amazon Bedrock | One setting (`COPILOT_PROVIDER=bedrock`) moves every feature from the Claude API to Bedrock | Amazon Bedrock, provider abstraction |
| MCP server | All of the above as tools for Claude Desktop, Claude Code or VS Code | MCP |
| Evals & traces | Quality gates on every feature; cost and latency per feature | Evals, LLM-as-a-judge, red teaming, observability |

## Architecture

![AI QA Copilot architecture](docs/architecture.svg)

How to read it:

1. **How you use it:** the web UI, the command line, or any AI client through the MCP server.
2. **Copilot features:** each box is one AI feature with its own file.
3. **Orchestration:** the pipeline chains the features, with a person approving the key steps.
4. **Shared services:** guardrails (safety checks), vector search over the documents, browser tools, and versioned prompts.
5. **Model gateway:** `llm.py` is the only place that talks to the model, so every call is checked, handled and traced the same way.
6. **Outside the app:** the Claude API, the Sauce Demo website, and the documents and data the copilot uses.

The yellow panel on the right is how quality is protected: unit tests with a fake model, offline tests of the real components, evals with an LLM judge, red-team attacks, the CI release gate, and the cost and latency dashboard.

## Quick start

```bash
cd AI-QA-Copilot-Project
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

pytest                                  # 51 tests, free: unit (fake model) + offline (real components)
python -m copilot.cli explore           # record Sauce Demo's live element map (free, no AI)
python -m copilot.cli index             # build the knowledge index
python -m copilot.cli search "postal code missing"
python -m copilot.cli duplicates "Finish button not working for error_user"
```

Then connect the real model and use every feature:

```bash
ant auth login                          # or set ANTHROPIC_API_KEY (see .env.example); never put keys in code
streamlit run app/streamlit_app.py      # the full web UI
python -m copilot.cli ask "Can I pay cash on delivery for a Rs 6,000 order?"
python -m copilot.cli pipeline "REQ-06 Checkout requires first name, last name and postal code."
python -m evals.run_evals               # quality report + release gate
python -m copilot.frameworks.langgraph_pipeline "REQ-06 Checkout requires first name, last name and postal code."
mcp dev copilot/mcp_server.py           # test the MCP tools in the MCP Inspector
```

To automate **another application**: copy `data/app_profiles/todomvc.json`, set its `base_url`, `allowed_hosts`, `login_steps` and the pages to visit, run `python -m copilot.cli explore <name>`, then set `COPILOT_APP=<name>`. Test generation and the agent then use that app's real locators and allowed hosts.

To run every feature on **Amazon Bedrock** instead of the Claude API: enable model access in the Bedrock console, configure AWS credentials, then set `COPILOT_PROVIDER=bedrock` and `AWS_REGION` (see `.env.example`). No feature code changes.

**Learn it step by step:** follow [docs/learning-path.md](docs/learning-path.md): 13 modules, each with concepts, files to read, commands, hands-on tasks and a checkpoint.

## Project map

| Path | Purpose |
| --- | --- |
| `copilot/config.py` | Provider (Claude API or Bedrock), models, prices, paths, allowed sites, limits |
| `copilot/llm.py` | The single gateway to the model: prompts, structured output, tools, refusals, tracing |
| `copilot/prompts/*.md` | Versioned prompts (first line `version: N`) |
| `copilot/schemas.py` | Pydantic models for every structured output |
| `copilot/guardrails.py` | PII masking, injection signals, size limits, citation validation |
| `copilot/rag/` | Chunking, Chroma index, retrieval, grounded Q&A |
| `copilot/app_profile.py`, `copilot/explore.py`, `data/app_profiles/` | Application profiles and the explorer: point the copilot at any web app |
| `copilot/analysis.py`, `testgen.py`, `triage.py` | Requirement analysis, test generation + code checks + runs, bug triage |
| `copilot/agents/` | Browser tools and the plain-English test agent |
| `copilot/pipeline.py` | Orchestration with human approvals (plain Python) |
| `copilot/frameworks/langgraph_pipeline.py` | The same pipeline in LangGraph: state, checkpointer, interrupts |
| `copilot/mcp_server.py` | MCP tools |
| `copilot/tracing.py` | JSONL traces, cost and latency summaries |
| `app/streamlit_app.py` | Web UI |
| `knowledge/` | The documents the copilot knows (edit them and re-index) |
| `data/` | Known bugs, English tests, eval datasets |
| `evals/` | Metrics, judges, eval runner and gate thresholds |
| `tests/` | Unit (fake model), offline (real components), eval gate |
| `generated_tests/` | Where verified AI-generated Playwright tests are written |
| `.github/workflows/ci.yml` | CI: free tests on every PR, eval gate nightly |

## Costs

Typical costs at the prices in `copilot/config.py` (check the current pricing page): an answer or analysis costs a fraction of a US cent to a few cents; an agent test run costs more (many steps); a full eval run is roughly 80 to 120 model calls. Every call is logged with its cost in `.data/traces.jsonl` and summarised by `python -m copilot.cli usage` and the UI's "Evals & traces" tab.

## Status of verification

The unit tests (fake model, including the LangGraph pipeline and the Bedrock switch) and offline tests (real Chroma, Playwright on the live Sauce Demo site, MCP, UI) pass. Features that call the Claude API are built to the current SDK and tested through the fake, but must be run once with your own API access before teaching; real model answers will vary, which is exactly what the evals measure.
