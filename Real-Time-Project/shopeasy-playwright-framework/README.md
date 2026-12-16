# ShopEasy Playwright Framework

The QA team's automation framework for [ShopEasy](../shopeasy-app/README.md): Python, Pytest and Playwright, about 175 tests across API, UI, end-to-end, contract, security, accessibility and visual checks. It starts its own copy of ShopEasy for every test worker, so it runs anywhere with one command, in parallel, in Chromium, Firefox and WebKit.

## Run it

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium firefox webkit

pytest -m smoke                         # the most important journeys (under a minute)
pytest -n 4                             # everything, 4 workers in parallel
pytest -m api                           # API tests only (no browser)
pytest tests/ui/test_cart.py --headed --slowmo 300     # watch one file
pytest -m "ui and not visual" --browser firefox --browser webkit -n 4
pytest --bugs-mode -n 4                 # the app with 7 deliberate bugs: which tests catch them?
pytest -n 4 --html=reports/report.html --self-contained-html
pytest -n 4 --alluredir=reports/allure && allure serve reports/allure
```

A failed UI test leaves a screenshot and a Playwright trace in `test-results/`:

```bash
playwright show-trace test-results/<test-folder>/trace.zip
```

## Results on the reference machine

| Run | Result |
| --- | --- |
| `pytest -n 4` (Chromium) | 174 passed in about 45 s, 4 runs in a row |
| UI, end-to-end and accessibility tests in Firefox and WebKit | 85 passed in each browser |
| `pytest --bugs-mode -n 4` | 19 failures, covering all 7 deliberate bugs |

## Structure

```
shopeasy-playwright-framework/
├── conftest.py                 fixtures: app, API clients, fresh customers, logged-in pages, products, guards
├── pytest.ini                  markers and default options (screenshots, traces)
├── config/
│   ├── settings.py             one place for settings: environments.json < .env < environment variables
│   └── environments.json       local (framework starts the app), dev, qa
├── framework/
│   ├── api/client.py           ShopEasyApi: auth, products, cart, orders, test_support; ok() for setup steps
│   ├── pages/                  page objects (one per page) and components/header.py
│   ├── data/builders.py        valid test data by default: address(pin="060001") changes one field
│   ├── data/users.py           the Customer created for a test
│   ├── schemas/contracts.py    JSON Schemas of the API responses
│   └── utils/                  app_server.py (start and stop ShopEasy), money.py ("Rs 1,299.00" -> 1299.0)
├── tests/
│   ├── api/                    auth, products, cart, orders, contract
│   ├── ui/                     login, register, catalogue, product page, cart, checkout, orders, admin, profile, help
│   ├── e2e/                    complete purchase journeys, hybrid API + UI
│   ├── a11y/                   axe-core scans, keyboard journey, ARIA snapshot
│   └── visual/                 screenshot baselines (created on first run)
└── docs/framework-guide.md     how it works and how to add tests
```

## Design decisions (and why)

| Decision | Why |
| --- | --- |
| Every test creates its own customer and products | Tests never depend on each other or on order, so they run in parallel and in any order |
| Setup through the API, checks in the UI | A UI test that needs a full cart builds it in milliseconds through the API, then tests only what it is about |
| Each xdist worker starts its own ShopEasy and database | Parallel workers cannot see each other's data |
| Customers log in with the API token in a cookie; the admin logs in once and reuses the saved state | Both real techniques; no test types a password it is not testing |
| Page objects expose locators, tests use `expect` | Assertions keep Playwright's retry; locators live in one place |
| User-facing locators (`get_by_role`, `get_by_label`), `data-testid` where text is not enough | Survive redesigns, and check accessibility for free |
| A guard fails any UI test with a JavaScript error | Bugs that show nothing on screen are still caught |
| Requirement IDs in test modules, matrix in [../docs/traceability.md](../docs/traceability.md) | Anyone can see what is tested and why |

More detail, and how to add your own tests: [docs/framework-guide.md](docs/framework-guide.md).
