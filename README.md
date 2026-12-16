# AI Test Engineer Course: 60 Days

A 60-day, hands-on course that takes testers from software testing basics to building and testing AI systems: manual testing with AI, Python and Playwright automation (UI, API, visual, mobile web, accessibility, performance and security), AI agents and MCP, LangChain and LangGraph, Amazon Bedrock, and evaluating LLM applications. Every Playwright lab runs against **ShopEasy**, a complete web shop with a REST API and a database that runs on your own computer, and the course ends with a team project sprint and a capstone.

## What's in this project

| Folder | What it is | Start here |
| --- | --- | --- |
| [Day-wise Notes](Day-wise%20Notes/) | The 60 days of notes: a real-job story each day, everyday comparisons for hard ideas, diagrams, labs with code, assignments, quizzes and interview questions | [Syllabus](Day-wise%20Notes/README.md) |
| [Industry Skills Modules](Day-wise%20Notes/Industry-Skills-Modules/) | Six extra days on skills job postings ask for: SQL and database testing, BDD (Gherkin), load testing (Locust, JMeter, k6), Playwright with TypeScript, AI classifier metrics (precision, recall, F1, bias, drift), AI red teaming (OWASP LLM Top 10) | [Modules](Day-wise%20Notes/Industry-Skills-Modules/README.md) |
| [Real-Time-Project](Real-Time-Project/) | ShopEasy (the app under test), a professional Playwright framework with about 175 tests, requirements, test plan, traceability, bug reports, bugs mode, CI, Docker, a Postman collection, runnable answers for every lab of Days 20 to 40, and the industry modules' labs | [Project README](Real-Time-Project/README.md) |
| [Phase-wise Demos](Phase-wise%20Demos/) | One demo project per phase on public demo sites, for extra practice and live teaching | [Demos overview](Phase-wise%20Demos/README.md) |
| [AI-QA-Copilot-Project](AI-QA-Copilot-Project/) | The advanced AI capstone: RAG, test generation, agents, MCP, evals, web UI, CI | [Project README](AI-QA-Copilot-Project/README.md) |
| [Interview-Prep](Interview-Prep/) | Product-company interview track: coding problems, test-design rounds, CS fundamentals with SQL, behavioural answers | [Interview prep](Interview-Prep/README.md) |

## Course at a glance

| Phase | Days | Focus |
| --- | --- | --- |
| 1 | 1-7 | Testing basics and AI foundations |
| 2 | 8-14 | AI for manual testing |
| 3 | 15-24 | Python and Playwright foundations |
| 4 | 25-32 | Advanced Playwright and AI-assisted automation |
| 5 | 33-40 | API, visual, mobile, accessibility and performance testing with Playwright |
| 6 | 41-47 | Building AI agents |
| 7 | 48-52 | Testing AI systems and evals |
| 8 | 53-60 | CI/CD, real-time project sprint, capstone and career |
| + | 6 modules | Industry skills: SQL, BDD, load testing, Playwright with TypeScript, AI classifier metrics, AI red teaming (each taken after a set day) |

## Getting started

Requirements: Python 3.10 or later, Google Chrome, Git, and Node.js 18+ (for Newman, the MCP Inspector, Playwright with TypeScript and promptfoo). Module 3 also uses JMeter (with Java 17+) and k6.

```bash
# 1. The practice shop
cd Real-Time-Project/shopeasy-app
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m shopeasy_app --reset          # http://127.0.0.1:8000  (API docs: /docs)

# 2. The test framework (in another terminal)
cd Real-Time-Project/shopeasy-playwright-framework
pip install -r requirements.txt
playwright install
pytest -m smoke                         # starts its own ShopEasy and runs the smoke tests
```

AI labs (Day 41 onwards) need Claude API access: run `ant auth login` or set `ANTHROPIC_API_KEY`. Day 47 optionally uses an AWS sandbox account with Amazon Bedrock. Never commit keys: `.env` files are ignored by `.gitignore`.

## Before teaching

- Run each lab's answer in `Real-Time-Project/course-labs` and `Real-Time-Project/industry-labs` once on your machine.
- Day 53's GitHub Actions pipeline and Day 54's Docker files were written but not run where the course was built: run them once.
- The phase-wise demos' READMEs use the original 45-day numbering; the syllabus has a mapping table.
