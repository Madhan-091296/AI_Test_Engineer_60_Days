# Course labs: runnable answers for the 60-day course

Every lab from Day 20 to Day 40 of the [60-day notes](../../Day-wise%20Notes/README.md) has a complete answer here, written and run against ShopEasy. Try the lab yourself first; then compare.

## Before running any lab

```bash
cd Real-Time-Project/shopeasy-app
python -m shopeasy_app --reset              # ShopEasy on http://127.0.0.1:8000; leave it running
```

In another terminal, a virtual environment with the labs' packages:

```bash
pip install pytest pytest-playwright pytest-xdist pytest-repeat pytest-html allure-pytest python-dotenv jsonschema pillow axe-playwright-python openpyxl
playwright install
```

## The labs

| Day | Folder | Run | Expected |
| --- | --- | --- | --- |
| 20 | [day20-locators](day20-locators/) | `python locator_harness.py` | 35 of 35 locators PASS |
| 21 | [day21-waiting](day21-waiting/) | `python waiting_lab.py` | six experiments, as printed in the Day 21 notes |
| 22 | [day22-tricky-elements](day22-tricky-elements/) | `python tricky_lab.py` | ten tasks, as printed in the Day 22 notes |
| 23 | [day23-pytest-suite](day23-pytest-suite/) | `pytest` | 15 passed |
| 24 | [day24-pom-framework](day24-pom-framework/) | `pytest` | 12 passed |
| 27 | [day27-contexts-and-login](day27-contexts-and-login/) | `pytest` | 6 passed |
| 28 | [day28-emulation](day28-emulation/) | `pytest` | 5 passed |
| 29 | [day29-network](day29-network/) | `pytest` | 9 passed |
| 30 | [day30-parallel-safe](day30-parallel-safe/) | `pytest -n 4` | 12 passed |
| 31 | [day31-reporting-and-config](day31-reporting-and-config/) | copy `.env.example` to `.env`, then `pytest -n 4 --alluredir=reports/allure` | 12 passed, 12 Allure results |
| 34 | [day34-api-with-playwright](day34-api-with-playwright/) | `pytest` | 12 passed |
| 36 | [day36-api-and-ui](day36-api-and-ui/) | `pytest` | 5 passed |
| 37 | [day37-visual](day37-visual/) | `pytest`, then `pytest` again | first run: 1 passed, 3 skipped (baselines); then 4 passed |
| 38 | [day38-mobile](day38-mobile/) | `pytest` | 11 passed |
| 39 | [day39-accessibility](day39-accessibility/) | `pytest` | 12 passed |
| 40 | [day40-performance-and-security](day40-performance-and-security/) | `pytest -s` | 11 passed (timings printed) |

Days 25, 26, 32, 33 and 35 use the main project instead: the [framework](../shopeasy-playwright-framework/README.md) (its `broken_examples/` folder for Day 26) and the [Postman collection](../postman/) (Day 33).

Notes:

- Days 23 and 24 reset ShopEasy's data before every test, which is why they must not run at the same time as other labs (Day 30 explains, and fixes it).
- Run each lab from its own folder, so its `conftest.py` is used.
