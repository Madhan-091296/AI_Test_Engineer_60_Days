# Day 31: Reporting, Configuration and Environments

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

A test suite is only useful if anyone can run it anywhere, and anyone can understand its results. Today you make your framework run against several environments without code changes, keep passwords out of the code, and produce reports that a manager, a developer and a CI system can each read: an HTML report, a JUnit file, an Allure report with steps and screenshots, logs and Playwright traces.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Environments, settings order, secrets and `.env`, logging, pytest-html, JUnit, Allure steps and attachments, traces, CI-ready defaults |
| Hands-on lab | 90 min | Add environments, secrets and Allure to the Day 30 framework; produce three kinds of report |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Run the same suite against several environments with one setting.
2. Keep secrets out of the code with environment variables and `.env`, and fail clearly when one is missing.
3. Produce HTML, JUnit and Allure reports with failure evidence.
4. Write Allure steps and labels that make a report readable by non-programmers.
5. Set CI-ready defaults so every run collects the same evidence.

**Before you start.** Day 30 done. `pip install allure-pytest python-dotenv`. For the Allure viewer: the Allure command-line tool (needs Java), https://allurereport.org/docs/install/.

## At work: where today's skill is used

> 🏢 **At work.** A logistics company's tests had the staging URL and an admin password typed into 30 files. The day the password changed, 30 files changed in one hurried commit, and the password sat in Git history for anyone to read. After a week of clean-up the URL lives in one config file, the password only in the CI secret store, and the nightly Allure report shows the business which journeys passed, with a screenshot of every failure.

## 1. Environments and settings

The same tests must run against a developer's laptop, a QA environment and staging. Keep the differences in configuration, choose with one variable:

`config/environments.json`:

```json
{
  "local":   {"base_url": "http://127.0.0.1:8000", "timeout_ms": 7000},
  "qa":      {"base_url": "https://qa.shopeasy.example", "timeout_ms": 10000},
  "staging": {"base_url": "https://staging.shopeasy.example", "timeout_ms": 10000}
}
```

```python
# utils/config_reader.py
"""Day 31: one place for settings. environments.json says WHERE to test (TEST_ENV picks one);
secrets come only from environment variables or a local .env file that is never committed."""
import json
import os
from functools import cache
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")                      # does nothing if there is no .env file


def required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Set the environment variable {name} (or put it in .env; see .env.example)")
    return value


@cache
def get_config() -> dict:
    env = os.getenv("TEST_ENV", "local")
    environments = json.loads((ROOT / "config" / "environments.json").read_text(encoding="utf-8"))
    if env not in environments:
        raise ValueError(f"Unknown TEST_ENV {env!r}; choose one of {sorted(environments)}")
    config = dict(environments[env], env=env)
    config["base_url"] = os.getenv("BASE_URL", config["base_url"])
    config["admin"] = {"email": os.getenv("ADMIN_EMAIL", "admin@shopeasy.test"), "password": required("ADMIN_PASSWORD")}
    return config
```

```bash
TEST_ENV=qa pytest -m smoke          # PowerShell: $env:TEST_ENV="qa"; pytest -m smoke
```

**Settings order** (later wins): the JSON file, then `.env`, then real environment variables. CI can change anything without touching code.

## 2. Secrets

> 💡 **In plain words:** a secret in code is a house key taped to the front door: everyone who walks past (everyone who can read the repository, forever) can use it.

- Secrets (passwords, tokens, API keys) live **only** in environment variables: on a laptop in a `.env` file that is in `.gitignore`, in CI in the CI system's secret store (Day 53).
- Commit a `.env.example` with the names and dummy values, so people know what to set.
- **Fail clearly** when a secret is missing. The lab's `required()` stops the run with "Set the environment variable ADMIN_PASSWORD (or put it in .env; see .env.example)" instead of a confusing login failure in test 37.
- Never print secrets in logs or reports; never put them in test names or parametrize ids.

`.env.example`:

```
# Copy to .env (which is in .gitignore) and fill in. Never commit .env.
TEST_ENV=local
ADMIN_EMAIL=admin@shopeasy.test
ADMIN_PASSWORD=Admin@123
```

## 3. Allure reporting

> 💡 **In plain words:** an Allure report is the dashboard of a car: at a glance you see what passed, what failed, how long it took, with screenshots and steps, instead of reading raw logs.

Allure produces a rich, interactive report: steps, attachments, history, categories.

```bash
pip install allure-pytest
pytest --alluredir=reports/allure
allure serve reports/allure          # needs the Allure command-line tool (Java required)
```

Install the Allure command line from https://allurereport.org/docs/install/ (for example with Scoop on Windows or Homebrew on macOS). If installing it is a problem, use pytest-html (Day 23) instead.

Steps and labels make the report readable by non-programmers:

```python
import allure


@allure.feature("Checkout")
@allure.story("Pay with UPI")
@pytest.mark.smoke
def test_complete_order(products, product_factory):
    item = product_factory(price=799.0, stock=1)
    with allure.step("Put the product in the cart"):
        cart = products.search(item["name"]).add_to_cart(item["name"]).header.open_cart()
    with allure.step("Fill the address and pay with UPI"):
        order = cart.checkout().fill_address().pay_with_upi().place_order()
    with allure.step("The order is confirmed with the right total"):
        expect(order.total).to_have_text("Rs 799.00")
```

Attach a screenshot and the URL when a test fails, from `conftest.py` (the Day 31 lab and the real-time framework have this hook):

```python
import allure
import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        page = item.funcargs["page"]
        allure.attach(page.screenshot(full_page=True), name="screenshot on failure",
                      attachment_type=allure.attachment_type.PNG)
        allure.attach(page.url, name="url", attachment_type=allure.attachment_type.TEXT)
```

The Playwright trace (`test-results/.../trace.zip`) is the deeper evidence: link or attach it too, so whoever reads the report can open it in the trace viewer.

### The other reports

| Report | Command | For |
| --- | --- | --- |
| Terminal | `pytest -v` | You, while working |
| pytest-html | `--html=reports/report.html --self-contained-html` | Sharing one file; screenshots of failures (Day 23 hook) |
| JUnit XML | `--junitxml=reports/junit.xml` | CI systems (GitHub Actions, Jenkins) count passes and failures |
| Allure | `--alluredir=reports/allure`, then `allure serve reports/allure` | Steps, features, history and trends for the whole team |
| Playwright traces | `--tracing retain-on-failure` | Replaying a failure step by step (Day 26) |
| Log file | `reports/test_run.log` (Day 24 logger) | What the framework did, in order |

Put the environment in the report so nobody wonders where the tests ran: the lab adds "Environment" and "Base URL" to the pytest-html summary.

## 4. CI-ready settings

Put the defaults the team always wants in `pytest.ini`, so a plain `pytest` does the right thing on every machine and in CI:

```ini
[pytest]
testpaths = tests
markers =
    smoke: quick checks of the main journeys, run on every change
    regression: the full regression suite
addopts = -v --screenshot only-on-failure --tracing retain-on-failure --output test-results
```

- Headless is the default; people add `--headed` when they want to watch.
- Pin the Playwright version in `requirements.txt`, and use the same version's Docker image in CI (Days 53 and 54), so browsers are identical everywhere.
- Upload `test-results/` and `reports/` from CI even when tests fail: that is where the evidence is.
- Reruns (`--reruns 1`) only if the team agrees, and only with a list of the tests that needed them (Day 26).

## 5. Hands-on lab (90 min)

Start from your Day 30 framework (or [course-labs/day30-parallel-safe](../../Real-Time-Project/course-labs/day30-parallel-safe/)).

1. **Environments (20 min).** Replace `config.json` with `environments.json` and the new config reader. Add `.env.example`, put `.env` in `.gitignore`.
2. **Fail clearly (10 min).** Run without `ADMIN_PASSWORD`: you must see the clear message, not a failed login. Then copy `.env.example` to `.env` and run again. Try `TEST_ENV=prod`: you must see the list of valid environments.
3. **Allure (30 min).** Add `@allure.feature`, `@allure.story` and three `allure.step` blocks to the order test, and the failure hook to `conftest.py`. Run `pytest -n 4 --alluredir=reports/allure` and open it with `allure serve reports/allure`. Break the order test on purpose: find the screenshot and the URL in the report.
4. **HTML and JUnit (15 min).** Produce both and open them. Which would you send to a manager, and which to a CI system?
5. **Compare (15 min)** with [course-labs/day31-reporting-and-config](../../Real-Time-Project/course-labs/day31-reporting-and-config/) and with the real-time framework's `config/settings.py` and `conftest.py`.

Result on the reference machine: 12 passed in parallel; 12 Allure result files, the order test with its three named steps.

## 6. Assignment (due before Day 32)

1. Add a `TEST_ENV=dev` environment for a ShopEasy you start on port 8001 (`python -m shopeasy_app --port 8001`), and run the smoke tests against it.
2. Add Allure features and stories to every test file, so the report groups tests by business area.
3. Search your course repository for anything that looks like a password or token (`git grep -i password`). Move each one to `.env`.

## 7. Quiz

<details><summary>1. How do you run the same tests against staging without changing code?</summary>

Keep per-environment settings in config, choose with an environment variable (`TEST_ENV=staging`), and feed the base URL to the `base_url` fixture.

</details>

<details><summary>2. Where should passwords live?</summary>

Only in environment variables: a `.env` file excluded from Git on laptops, the CI secret store in pipelines. Never in code, config files, logs or reports.

</details>

<details><summary>3. Why should a missing secret stop the run immediately?</summary>

Otherwise it shows up later as a confusing failure (a failed login in some test), and people waste time debugging the wrong thing.

</details>

<details><summary>4. What does Allure add over a basic HTML report?</summary>

Steps, attachments, features and stories, history and trends between runs, and failure categories.

</details>

<details><summary>5. Which report does a CI system read, and why?</summary>

JUnit XML: a standard format CI systems use to count, show and track passes and failures.

</details>

<details><summary>6. Why put `--tracing retain-on-failure` in `pytest.ini` instead of typing it?</summary>

So every run, by every person and in CI, keeps the same evidence without anyone remembering the option.

</details>

## 8. Interview questions with model answers

<details><summary>1. How do you handle environments and secrets in your framework?</summary>

One JSON file of environments, chosen with `TEST_ENV`, with environment variables overriding any value; secrets only from environment variables (a `.env` file in `.gitignore` locally, the CI secret store in pipelines), with a clear failure when one is missing, and never in logs or reports.

</details>

<details><summary>2. What reports does your framework produce, and who reads them?</summary>

The terminal for the person running it; a self-contained HTML report with failure screenshots to share; JUnit XML for the CI system; Allure with steps, features and history for the team and managers; and Playwright traces and a log file for whoever debugs a failure.

</details>

## 9. Recap

1. Environments in config, chosen with one variable; environment variables win.
2. Secrets only in environment variables or `.env`; fail clearly when missing.
3. HTML to share, JUnit for CI, Allure for the team, traces for debugging.
4. Allure steps and labels make a report readable by non-programmers.
5. CI-ready defaults in `pytest.ini`: the same evidence on every run.
