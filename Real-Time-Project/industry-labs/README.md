# Industry labs: runnable answers for the six industry skills modules

Each folder is the complete, tested lab for one [industry skills module](../../Day-wise%20Notes/README.md#industry-skills-modules). Read the module's notes first, try the tasks, then compare with the code here.

## Set-up

A virtual environment with the course packages plus the modules' extras:

```bash
pip install pytest pytest-playwright pytest-xdist allure-pytest pytest-bdd locust
playwright install
```

Labs 1, 2 and 4 start their **own** ShopEasy (a free port and a temporary database), so you do not need one running. Lab 3 tests a ShopEasy **you** start. Labs 5 and 6 need no app and no API key.

## The labs

| Module | Folder | Run | Expected |
| --- | --- | --- | --- |
| 1 SQL and database testing | [m1-sql-database-testing](m1-sql-database-testing/) | `pytest`; then `pytest --bugs-mode` | 22 passed; in bugs mode 3 failed (bugs 4 and 6) |
| | | with ShopEasy running: `python seed_orders.py`, then `python query.py --file practice.sql` | six orders SE-10001 to SE-10006; 15 query results |
| 2 BDD with pytest-bdd | [m2-bdd-pytest-bdd](m2-bdd-pytest-bdd/) | `pytest -v`; `pytest -m smoke`; `pytest --bugs-mode` | 14 passed; 3 passed, 11 deselected; 2 failed (bugs 1 and 2) |
| 3 Load testing | [m3-load-testing](m3-load-testing/) | ShopEasy running, then `locust -f locustfile.py --host http://127.0.0.1:8000 --headless -u 20 -r 5 -t 30s --only-summary` | `THRESHOLDS MET`, exit code 0 |
| | | the same with `-u 100 -r 25` | `THRESHOLDS MISSED` (log-in is the bottleneck), exit code 1 |
| | | `locust -f locustfile.py,spike_shape.py --host http://127.0.0.1:8000 --headless --only-summary` | a 60-second spike; thresholds missed during the jump |
| | | `jmeter -n -t jmeter/shopeasy-load.jmx -Jport=8000 -l results/jmeter.jtl -e -o results/jmeter-report` | 142 samples, 0 errors; HTML report |
| | | `k6 run -e BASE_URL=http://127.0.0.1:8000 k6/shopeasy-load.js` | all thresholds ✓, exit code 0 |
| 4 Playwright with TypeScript | [m4-playwright-typescript](m4-playwright-typescript/) | `npm install`, `npm run typecheck`, `npx playwright test` | 23 passed (chromium, firefox, mobile) |
| | | `BUGS_MODE=1 npx playwright test --project=chromium` | 3 failed (bugs 1, 3 and 5), 8 passed |
| 5 AI classifier metrics | [m5-ai-classifier-metrics](m5-ai-classifier-metrics/) | `python evaluate.py --errors`; `python drift.py`; `pytest` | accuracy 0.92, macro F1 0.92; DRIFT; 22 passed, 4 xfailed |
| 6 AI red teaming | [m6-ai-red-teaming](m6-ai-red-teaming/) | `python redteam.py`; `pytest` | 100% attack success without guardrails, 0% with; 43 passed, 1 xfailed |
| | | `python promptfoo/serve_agent.py`, then `npx promptfoo@latest eval -c promptfoo/promptfooconfig.yaml --no-cache` | 7 passed (6 failed with `--unguarded`) |

Notes:

- Lab 3: run load tests only against a ShopEasy you started yourself. Results go to `results/` (ignored by Git). Your timings will differ from the notes; the pattern (log-in slows first) should not.
- Lab 4: if `python` on your PATH is not the environment with ShopEasy's packages, set `PYTHON` to that environment's Python first. Stop any ShopEasy already on port 8100 before bugs mode.
- These labs were run on Windows 11 with Python 3.13, Playwright 1.66, Node.js 24, Locust 2.48, JMeter 5.6.3 on Java 21, k6 2.4 and promptfoo 0.127.
