# <Project name>

> One sentence: what problem this solves and for whom.
> Example: "An AI-assisted Playwright framework that tests the Sauce Demo store end to end and blocks releases when quality drops."

![CI](https://github.com/<you>/<repo>/actions/workflows/tests.yml/badge.svg)

## What it does

- 3 to 5 bullets, each a capability with a number ("38 UI tests across login, cart and checkout").

## Design

```
<one simple diagram: components and what calls what>
tests/ -> pages/ -> BasePage -> Playwright -> browser
                           \-> utils (config, data, logging)
CI: GitHub Actions -> pytest -> reports + traces as artifacts
```

Key decisions and why (2 to 4 lines). Example: "Playwright over Selenium for auto-waiting and tracing; saved login state to cut suite time by 40%."

## How to run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
pytest -m smoke
```

Secrets: set `ANTHROPIC_API_KEY` (or `ant auth login`) for AI parts. Nothing secret is stored in this repository.

## Results

See [docs/results.md](docs/results.md). Headline numbers:

| Metric | Value |
| --- | --- |
| Tests | |
| Suite time (serial → parallel) | |
| Pass rate over 5 runs (flakiness) | |
| Time saved with AI (from the AI usage log) | |

## How AI was used

What AI generated, what was kept, edited or deleted, and how it was verified.

## Limitations and next steps

Be honest: what does not work yet, and what you would do with another week.
