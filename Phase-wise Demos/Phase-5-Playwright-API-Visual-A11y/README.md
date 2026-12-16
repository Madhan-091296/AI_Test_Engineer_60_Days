# Phase 5 Demo: API, Visual, Mobile, Accessibility, Performance and Security Testing with Playwright (Days 26-29)

Everything a tester checks beyond the UI happy path, in one runnable project: a Postman collection to explore the API by hand, then, all in Playwright, API tests with `APIRequestContext`, API and UI checked together, visual regression, mobile web emulation, accessibility scans and ARIA snapshots, front-end performance budgets, and security checks.

## Concept → code map

| Day | Concept | Where to show it |
| --- | --- | --- |
| 26 | REST, methods, status codes, headers, auth; Postman collection, environment, variables, tests, Newman | [postman/](postman/) |
| 26 | First API calls from code: query parameters, JSON bodies, `response.ok` | [tests/api/test_first_calls.py](tests/api/test_first_calls.py) |
| 27 | API client, request context fixture, token, fixtures with cleanup, JSON Schema, findings | [api/booking_client.py](api/booking_client.py), [tests/api/conftest.py](tests/api/conftest.py), [schemas/](schemas/), [tests/api/test_booking_api.py](tests/api/test_booking_api.py) |
| 27 | API and UI together: UI shows what the API returns, the UI's own API call, UI when the API fails | [tests/hybrid/test_api_and_ui.py](tests/hybrid/test_api_and_ui.py) |
| 27 | AI-generated API tests from an OpenAPI spec | step 3 below (Petstore spec) |
| 28 | Visual regression: baselines, stable screenshots, masks, element screenshots, diff images | [tests/visual/](tests/visual/) |
| 28 | Mobile web: devices, touch, orientation, responsive layouts | [tests/mobile/test_mobile_web.py](tests/mobile/test_mobile_web.py) |
| 29 | Accessibility: axe-core scan, keyboard-only journey, ARIA snapshot | [tests/a11y/test_accessibility.py](tests/a11y/test_accessibility.py) |
| 29 | Performance: navigation timing, LCP, page weight, slow network | [tests/perf/test_page_performance.py](tests/perf/test_page_performance.py) |
| 29 | Security: HTTPS, access control, XSS, security headers, cookie flags | [tests/security/test_security_checks.py](tests/security/test_security_checks.py) |

## Setup

```bash
cd "Phase-5-Playwright-API-Visual-A11y"
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

API tests need no browser: `APIRequestContext` sends HTTP requests directly.

For step 1: the Postman app (https://www.postman.com/downloads) and Node.js 18+ for Newman (`npx newman`).

## Live demo steps

### 1. Postman (Day 26, 20 min)

1. Import `postman/restful-booker.postman_collection.json` and `postman/restful-booker.postman_environment.json`. Select the environment.
2. Send the requests in order. Show the request parts (method, URL, headers, JSON body) and the response (status, headers, body, time).
3. Open the tests of "02 Auth" and "03 Create" (Scripts > Post-response): the checks, and `pm.environment.set` passing `token` and `bookingId` to later requests.
4. Point out the API's quirks: `/ping` returns 201, DELETE returns 201. Real APIs have quirks; tests document them.
5. Run the whole collection with the Collection Runner, then from the command line (this is how CI runs it):

```bash
cd postman
npx newman run restful-booker.postman_collection.json -e restful-booker.postman_environment.json
```

Expected: 9 requests, 15 assertions, 0 failed. Then say: "Postman is where we explore. Now the same checks in code, as a regression suite."

### 2. First API calls from code (Day 26, 15 min)

```bash
pytest tests/api/test_first_calls.py -v
```

Open the file and the browser side by side. Paste https://jsonplaceholder.typicode.com/posts?userId=2 into the browser: that is a GET request, and the JSON on screen is the response body. Then show each test: path and query parameters, the `content-type` header, a POST that returns 201, a 404 for an unknown id, and `response.ok`.

Then open https://www.saucedemo.com with DevTools (F12) on the **Network** tab: every page is built from requests like these. Testers read this tab every day.

### 3. The Restful Booker suite (Day 27, 25 min)

```bash
pytest -m api -v
```

Walk through: `api_request` (one context with the base URL, an `Accept` header and a timeout), `BookingClient` (one place for paths and auth), the `booking_id` fixture (creates data, yields, deletes it: independent tests), `validate(..., schema=...)`, `expect(response).to_be_ok()`, the parametrised test. Expected: 21 passed.

Then show the two `finding` tests: they pass **because the bugs exist** (bad credentials return 200 instead of 401; a missing field returns 500 instead of 400). Discuss: we report these as bugs and keep the tests so we notice when they are fixed.

### 4. AI-generated API tests from a spec or a collection (Day 27, 15 min)

Open https://petstore3.swagger.io and its spec (https://petstore3.swagger.io/api/v3/openapi.json). Paste the `/pet` part into an AI tool with the Day 27 prompt (Playwright `APIRequestContext`, our client pattern, only status codes in the spec, record unknown behaviour with a comment). Review the result: does it use the request fixture? Invented status codes? Tests independent, with cleanup? Run them. Then give the AI the Postman collection from step 1 and ask for the same Playwright tests: compare the two results.

### 5. API and UI together (Day 27, 10 min)

```bash
pytest -m hybrid -v --headed
```

The fruit page gets its list from `/api/v1/fruits`. The tests check that the UI shows exactly what the API returns, validate the API call the UI makes against a schema, record a finding (wrong `content-type`), and show what the user sees when the API returns 500: an empty list with no error message. Ask the class: is that a bug?

### 6. Visual regression (Day 28, 15 min)

```bash
pytest -m visual       # first run: saves baselines in visual/baseline/chromium/ (skipped)
pytest -m visual       # second run: compares
```

`test_visual_bugs_are_detected` logs in as `visual_user` (deliberate layout bugs) and proves the comparison catches them. Open `visual/diff/chromium/inventory_visual_user.png`: the changes are painted red. Upload the baseline and the actual image to an AI chat with vision and compare its list of differences with the diff image.

Point out `stable_screenshot`: animations off, cursor hidden, and the footer (it shows the current year) masked. After an approved design change: `pytest -m visual --update-snapshots`.

Baselines depend on the machine (fonts, screen scaling) and the browser: create them where the tests run, and in CI use the same container every time.

### 7. Mobile web (Day 28, 10 min)

```bash
pytest -m mobile -v --headed --slowmo 300
```

The same shopping journey on an iPhone 13, a Pixel 7, an iPad Mini and a phone turned sideways, using taps. The product grid has one column on phones and tablets and two on a desktop. No page wider than the phone screen.

### 8. Accessibility (Day 29, 10 min)

```bash
pytest -m a11y -s
```

The scan fails only on WCAG A/AA rules and prints best-practice findings (on the login page: `page-has-heading-one` and `region`). Open `reports/a11y-login.txt`, then ask AI to explain each finding in plain words and suggest the fix. The keyboard test logs in with Tab and Enter only. The ARIA snapshot test checks what a screen reader announces for the login form.

### 9. Performance (Day 29, 10 min)

```bash
pytest -m perf -s
```

Real numbers from a trial run: time to first byte 281 ms, load 828 ms, LCP 1,176 ms, 9 requests and 252 KB; with a slow network the load took 4,909 ms instead of 791 ms. The finding test times the login of `performance_glitch_user` (deliberately slow): 5.3 s against 1.4 s for `standard_user` in the same run. Change `BUDGET["lcp_ms"]` to `500` and watch the budget fail. Load testing with many users needs a load tool: see the Day 29 notes.

### 10. Security (Day 29, 10 min)

```bash
pytest -m security -v
```

| OWASP | Check | Test |
| --- | --- | --- |
| A01 Access control | Open the products page without logging in | `test_products_page_needs_login` |
| A01 Access control | PUT without a token → 403 | `test_update_without_token_is_forbidden` (API) |
| A03 Injection | Script tags as checkout names: nothing runs | `test_script_in_a_form_field_is_not_run` |
| A05 Misconfiguration | No HSTS, CSP, X-Frame-Options or X-Content-Type-Options header | `test_finding_security_headers_missing` |
| A05 Misconfiguration | Missing field → 500 instead of 400 | `test_finding_missing_field_returns_500` (API) |
| A07 Auth failures | Session cookie without HttpOnly and Secure | `test_finding_session_cookie_not_protected` |
| A07 Auth failures | Wrong password → 200 instead of 401 | `test_finding_bad_credentials_return_200` (API) |

Test only applications you are allowed to test.

## Break it on purpose

| Break | What students see |
| --- | --- |
| In Postman, delete the `pm.environment.set("token", ...)` line in "02 Auth" and run the collection | The update requests get 403: why values are passed between requests |
| Change `"totalprice": {"type": "integer"}` to `"string"` in the schema | Schema validation fails with the exact path |
| Remove `headers=self._auth(token)` from `BookingClient.update` | Update tests get 403 |
| Remove `mask=[...]` from `stable_screenshot` and change your computer's date to next year | The footer's year changes and the visual test fails: why masks exist |
| Set `BUDGET["load_ms"] = 100` | The performance budget test fails with the real timing |
| In the ARIA snapshot test, change `textbox "Username"` to `textbox "User name"` | The test shows the accessibility tree it found: the name a screen reader announces |

## Student exercises (make it your own)

1. Build a Postman collection for https://petstore3.swagger.io `/pet` with tests, run it with Newman, then automate the same checks in Playwright with schema validation and cleanup.
2. Add a hybrid test: create a booking through the API, then search for it through the API again with a different client, and compare.
3. Scan the cart and checkout pages for accessibility and write up the findings.
4. Add a visual test of the cart page with two products, masking anything that changes.
5. Set a performance budget for the products page after login and test it on a slow network.
