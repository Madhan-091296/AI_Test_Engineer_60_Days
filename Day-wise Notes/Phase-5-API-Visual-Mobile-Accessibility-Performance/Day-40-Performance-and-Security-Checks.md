# Day 40: Performance and Security Checks

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

A page can pass every functional test and still be painfully slow on a phone, or easy to attack. Today you automate two kinds of quality checks with Playwright: **front-end performance** (load time, Largest Contentful Paint, page weight, slow networks and budgets) and **security** basics (headers, cookies, access control, injection, sessions). You also learn where Playwright stops: load testing with thousands of users needs a load tool. This day ends Phase 5.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 55 min | Web Vitals, budgets, slow networks, load testing in one minute, OWASP Top 10, security checks with Playwright |
| Hands-on lab | 95 min | Five performance budgets and six security checks on ShopEasy; Phase 5 review |
| Recap | 15 min | Phase 5 recap |

**Learning objectives.** After today you can:

1. Measure what one user waits for in a real browser, and fail the build when a budget is broken.
2. Test a page on a slow network.
3. Explain load, stress, spike and soak tests and percentiles, and when a load tool is needed.
4. Explain the OWASP Top 10 and automate basic checks: headers, cookies, access control, injection, logout.
5. Know which security tests belong to specialists.

**Before you start.** Day 39 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A ticket-booking site passed every functional test, then took 9 seconds to show seats on a 4G phone, and a researcher found that changing the booking number in the address showed other people's tickets. Both were findable by automated checks that run in seconds; the team now runs performance budgets and access-control tests next to the functional suite.

## 1. Front-end performance with Playwright

> 💡 **In plain words:** front-end performance is how long **one** customer waits in front of the screen: until something useful appears, until the page responds to a tap. It is measured in a real browser, which is exactly what Playwright runs.

The numbers that matter to users, from Google's **Core Web Vitals** and the browser's timing data:

| Metric | Meaning | Good |
| --- | --- | --- |
| TTFB (time to first byte) | Server and network delay before anything arrives | under 800 ms |
| LCP (Largest Contentful Paint) | When the biggest text or image is shown: "the page looks loaded" | 2.5 s or less (poor: over 4 s) |
| CLS (Cumulative Layout Shift) | How much the page jumps around while loading | 0.1 or less |
| INP (Interaction to Next Paint) | How quickly the page reacts to clicks and taps | 200 ms or less |
| Load time | When the `load` event fired | Set your own budget |
| Page weight and requests | Bytes and number of files downloaded | Set your own budget |

Playwright reads these from the browser with `page.evaluate`, listens to requests for page weight, and can slow the network down through the Chrome DevTools Protocol (CDP, Chromium only).

### ShopEasy's budgets

```python
"""Day 40: front-end performance budgets for ShopEasy, measured in a real browser."""
import time

import pytest
from playwright.sync_api import Browser, Page, expect

BUDGET = {"load_ms": 3000, "lcp_ms": 2500, "page_kb": 500, "requests": 20, "products_ready_ms": 2500}
NAVIGATION = """() => { const n = performance.getEntriesByType('navigation')[0];
  return {ttfb: n.responseStart, dom_ready: n.domContentLoadedEventEnd, load: n.loadEventEnd}; }"""
LCP = """() => new Promise(resolve => new PerformanceObserver(list => {
  const e = list.getEntries(); resolve(e[e.length - 1].startTime); }).observe({type: 'largest-contentful-paint', buffered: true}))"""


def test_navigation_timing(page: Page):
    page.goto("/products", wait_until="load")
    timing = page.evaluate(NAVIGATION)
    print(f"TTFB {timing['ttfb']:.0f} ms, DOM ready {timing['dom_ready']:.0f} ms, load {timing['load']:.0f} ms")
    assert timing["load"] < BUDGET["load_ms"], timing


def test_time_until_the_products_are_shown(page: Page):
    """What the user waits for: from opening the page until the product cards are there."""
    start = time.perf_counter()
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    waited_ms = (time.perf_counter() - start) * 1000
    print(f"products shown after {waited_ms:.0f} ms (the API adds about 300 ms on purpose)")
    assert waited_ms < BUDGET["products_ready_ms"]


@pytest.mark.only_browser("chromium")
def test_largest_contentful_paint(page: Page):
    page.goto("/products", wait_until="load")
    lcp = page.evaluate(LCP)
    print(f"LCP {lcp:.0f} ms")
    assert lcp < BUDGET["lcp_ms"]


@pytest.mark.only_browser("chromium")
def test_page_weight(page: Page):
    sizes = []
    page.on("requestfinished", lambda r: sizes.append(r.sizes()["responseBodySize"]))
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    print(f"{len(sizes)} requests, {sum(sizes) / 1024:.0f} KB")
    assert sum(sizes) / 1024 < BUDGET["page_kb"] and len(sizes) < BUDGET["requests"]


@pytest.mark.only_browser("chromium")
def test_slow_network(browser: Browser, base_url):
    """A slow mobile network (400 ms latency, 400 kbit/s): does the page still load within 5 seconds?"""
    context = browser.new_context(base_url=base_url)
    page = context.new_page()
    cdp = context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 400,
                                                   "downloadThroughput": 400 * 1024 / 8, "uploadThroughput": 400 * 1024 / 8})
    start = time.perf_counter()
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8, timeout=15_000)
    waited = time.perf_counter() - start
    print(f"slow network: products shown after {waited:.1f} s")
    assert waited < 5
    context.close()
```

Numbers from a run on the reference machine (ShopEasy on the same computer, so the network is instant): TTFB 12 ms, load 90 ms, products shown after 422 ms (ShopEasy adds about 300 ms to its product API on purpose), LCP 76 ms, 4 requests and 25 KB; on the emulated slow network the products took 2.2 s. On a real server, expect much bigger numbers: set budgets from measurements of your own environment, then tighten them.

## 2. Load testing in one minute

Playwright measures one user's experience. It is **not** a load testing tool: a thousand real browsers would need many machines and would measure your test machines, not the server. Load testing sends many lightweight requests with a dedicated tool.

![Performance test types](../images/d30-perf-types.svg)

> 💡 **In plain words:** **load** test: a normal busy Saturday in a shop. **Stress** test: Black Friday, until something breaks. **Spike** test: a bus full of tourists arriving at once. **Soak** test: staying open for 48 hours straight to see what wears out.

| Type | Question | Shape of load |
| --- | --- | --- |
| Load | Does it meet targets at expected traffic? | Ramp up to normal peak, hold |
| Stress | Where does it break, and how does it recover? | Increase until failure |
| Spike | Can it handle a sudden jump? | Sudden burst (a sale starts) |
| Soak / endurance | Does it degrade over time (memory leaks)? | Normal load for hours |
| Scalability | Does adding servers add capacity? | Load at different infrastructure sizes |
| Volume | Does it cope with large data? | Big database, large files |

> 💡 **In plain words:** **P95 response time** means 95 of every 100 customers were served within this time; it shows the experience of the unlucky ones, which an average hides.

| Metric | Meaning | Why it matters |
| --- | --- | --- |
| Response time | Time from request to full response | User experience |
| Percentiles (P50, P90, P95, P99) | P95 = 95% of requests were faster than this | Averages hide slow outliers; targets use P95 or P99 |
| Throughput (RPS) | Requests handled per second | Capacity |
| Error rate | % of failed requests | Stability under load |
| Concurrent users | Users active at the same time | Load level |
| CPU, memory, DB connections | Server resource use | Where the bottleneck is |

Example target (SLA): "At 500 concurrent users, P95 response time under 800 ms and error rate under 1%."

**Why percentiles?** If 95 requests take 200 ms and 5 take 10 seconds, the average is about 690 ms, which looks fine, but 1 user in 20 waits 10 seconds. P95 or P99 shows that.

| Tool | Notes |
| --- | --- |
| **k6** | JavaScript test scripts; command line; easy in CI |
| **Locust** | Python test scripts; web UI with live charts |
| **JMeter** | Java GUI tool; very widely used; test plans in XML |
| Gatling | Scala, Java or Kotlin; strong reports |

A useful split: load tools hammer the **API** with many virtual users, while a Playwright test measures **one real browser** during the load, to see what a user experiences when the server is busy.

Rules:

- **Only load test systems you own or have written permission to test.** A load test against someone else's site can look like an attack.
- Test in a production-like environment, never production without approval.
- Start small, increase step by step, and watch the server metrics, not only the client.
- Think time: real users pause between clicks; add waits so the load is realistic.

## 3. Security basics: OWASP Top 10

![OWASP Top 10](../images/d31-owasp.svg)

> 💡 **In plain words:** security testing is checking the locks, windows and alarm of a house the way a burglar would, before a real burglar does.

The **OWASP Top 10** lists the most critical web application security risks (2021 edition):

| # | Risk | Tester-level check |
| --- | --- | --- |
| A01 | Broken access control | Change an id in the URL or API (`/orders/1002`) to view another user's data |
| A02 | Cryptographic failures | Is the site HTTPS everywhere? Are passwords or card numbers visible in responses or logs? |
| A03 | Injection (SQL, command, XSS) | Enter `' OR '1'='1` and `<script>alert(1)</script>` in fields; check they are handled safely |
| A04 | Insecure design | Missing rate limits, e.g. unlimited OTP attempts |
| A05 | Security misconfiguration | Default passwords, detailed error pages with stack traces, directory listing |
| A06 | Vulnerable and outdated components | Old library versions (scanners such as Dependabot, OWASP Dependency-Check) |
| A07 | Identification and authentication failures | Weak passwords allowed, no lockout, session not ending at logout |
| A08 | Software and data integrity failures | Unsigned updates, untrusted plugins |
| A09 | Security logging and monitoring failures | Failed logins not logged or alerted |
| A10 | Server-side request forgery (SSRF) | A URL input that makes the server fetch internal addresses |

Testers are not penetration testers, but they should run these basic checks and report findings. **Only test applications you are authorised to test.** Tools for deeper work: OWASP ZAP and Burp Suite.

## 4. Security checks with Playwright

| Check | How in Playwright |
| --- | --- |
| HTTPS everywhere | `page.url.startswith("https://")`; listen for `http://` requests |
| Access control (A01) | Open protected pages and APIs without login, or as the wrong user (two contexts, Day 27) |
| Injection and XSS (A03) | Type script payloads; fail if a `dialog` event fires or the text is not shown as text |
| Security headers (A05) | `playwright.request` (or `page.request`) and read `response.headers` |
| Error pages (A05) | Mock or trigger errors; the page must not show stack traces |
| Session cookies (A07) | `context.cookies()`: `httpOnly`, `secure`, `sameSite` |
| Logout (A07) | After logout, the saved storage state must no longer give access |
| Rate limits (A04) | A few repeated wrong logins through the API: is there a lockout? (keep it small, and only on systems you may test) |


ShopEasy was built with these protections, so the checks below **pass**; the Phase 5 demo shows the same checks finding real weaknesses on a public site (no security headers, a login cookie readable by JavaScript).

```python
"""Day 40: security checks a tester can automate on ShopEasy (only ever on systems you may test)."""
import uuid

from playwright.sync_api import Page, expect


def new_token(page: Page) -> str:
    email = f"sec.{uuid.uuid4().hex[:8]}@shopeasy.test"
    page.request.post("/api/auth/register", data={"name": "Sec Tester", "email": email, "password": "Passw0rd!"})
    return page.request.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]


def test_security_headers(page: Page):
    """A05 Misconfiguration: ShopEasy sends these protective headers on every response."""
    headers = page.request.get("/products").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "SAMEORIGIN"
    assert headers["referrer-policy"] == "same-origin"


def test_session_cookie_flags(page: Page):
    """A07: JavaScript cannot read the login cookie (HttpOnly) and other sites do not send it (SameSite=Lax).
    'Secure' is off because the practice shop runs on plain http; on a real https site it must be on.
    Log in through the FORM: a cookie a test adds itself (add_cookies) would only show the test's own flags."""
    email = f"sec.{uuid.uuid4().hex[:8]}@shopeasy.test"
    page.request.post("/api/auth/register", data={"name": "Sec Tester", "email": email, "password": "Passw0rd!"})
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_be_visible()
    cookie = next(c for c in page.context.cookies() if c["name"] == "session")
    assert cookie["httpOnly"] is True and cookie["sameSite"] == "Lax"
    assert "session" not in page.evaluate("document.cookie")      # invisible to JavaScript


def test_access_control_on_pages_and_api(page: Page, base_url):
    """A01: a customer cannot open the admin page or call the admin API."""
    token = new_token(page)
    page.context.add_cookies([{"name": "session", "value": token, "url": base_url}])
    page.goto("/admin")
    expect(page.get_by_test_id("forbidden")).to_be_visible()
    response = page.request.post("/api/products", data={"name": "Hack", "category": "Home", "price": 1, "stock": 1})
    assert response.status == 403


def test_other_customers_order_is_not_found(page: Page, base_url):
    """A01 (IDOR): change the order number in the address: someone else's order must not be shown."""
    owner = new_token(page)
    page.request.post("/api/cart/items", data={"product_id": 1}, headers={"Authorization": f"Bearer {owner}"})
    number = page.request.post("/api/orders", headers={"Authorization": f"Bearer {owner}"}, data={
        "full_name": "Owner", "phone": "9876543210", "address": "12 MG Road", "city": "Pune", "state": "Maharashtra",
        "pin": "411001", "payment_method": "upi", "upi_id": "owner@okbank"}).json()["number"]
    page.context.add_cookies([{"name": "session", "value": new_token(page), "url": base_url}])
    page.goto(f"/orders/{number}")
    expect(page.get_by_test_id("not-found")).to_have_text("We could not find that order.")


def test_script_in_a_review_is_shown_as_text(customer_page: Page):
    """A03 Injection (stored XSS): a review containing a script is stored and shown, but never run."""
    dialogs = []
    customer_page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    customer_page.goto("/products/9")
    payload = "<img src=x onerror=alert('xss')> Great mug"
    customer_page.get_by_label("Rating").select_option("4")
    customer_page.get_by_label("Comment").fill(payload)
    customer_page.get_by_role("button", name="Submit review").click()
    expect(customer_page.get_by_test_id("review-list")).to_contain_text(payload)
    customer_page.reload()                                   # stored XSS runs when the page is shown again
    expect(customer_page.get_by_test_id("review-list")).to_contain_text(payload)
    assert dialogs == []


def test_logout_ends_the_session_on_the_server(customer_page: Page, base_url):
    """A07: after logging out, the old session cookie must stop working."""
    customer_page.goto("/products")
    old_cookie = next(c for c in customer_page.context.cookies() if c["name"] == "session")
    customer_page.get_by_role("button", name="Log out").click()
    expect(customer_page).to_have_url(f"{base_url}/login")
    customer_page.context.add_cookies([old_cookie])          # an attacker who stole the old cookie
    customer_page.goto("/cart")
    expect(customer_page).to_have_url(f"{base_url}/login?next=/cart")
```

A lesson from writing `test_session_cookie_flags`: the first version used a fixture that **added the session cookie itself** with `add_cookies`, and the test failed: it was checking the flags the test had set, not the ones the server sets. To test the server's cookie, let the server set it: log in through the form.

Deeper security testing (scanning, penetration testing) is for specialists with tools such as OWASP ZAP and Burp Suite. Test only systems you are allowed to test.

## 5. Hands-on lab (95 min)

### Part A: Performance (35 min)

Write the five budget tests (navigation timing, time until the products are shown, LCP, page weight, slow network). Run them three times: how much do the numbers vary? Then start ShopEasy with `SHOPEASY_LATENCY_MS=3000` and run again: which budgets break?

### Part B: Security (45 min)

Write the six checks: security headers, session cookie flags (log in through the form), access control on the admin page and API, someone else's order (IDOR), a script in a review (stored XSS), and logout ending the session on the server.

Compare with [course-labs/day40-performance-and-security](../../Real-Time-Project/course-labs/day40-performance-and-security/) (expected: 11 passed).

### Part C: Phase 5 review (15 min)

For ShopEasy's checkout, list which checks you would automate at each level: API, UI, hybrid, visual, mobile, accessibility, performance and security.

## 6. Assignment (due before Day 41)

1. Write a k6 or Locust plan for ShopEasy on paper: which API, how many users, what targets (for example P95 under 800 ms), and which Playwright test you would run during the load.
2. Add a check that `POST /api/products` with a price of 0 is refused (422), and run it with `--bugs-mode` in the real-time framework: what happens?
3. Write a one-page "quality checks" report for ShopEasy: performance, security and accessibility results with evidence.

## 7. Phase 5 review quiz

<details><summary>1. Which Playwright object sends API requests without a browser?</summary>

`APIRequestContext`, from `playwright.request.new_context()` (or `page.request`, which shares the page's cookies).

</details>

<details><summary>2. Which HTTP status should a POST with a missing required field return?</summary>

400 (or 422), with a clear error message. Never 500.

</details>

<details><summary>3. Why must visual baselines be kept per browser and made on the machine that runs the tests?</summary>

Browsers and operating systems draw text and shapes slightly differently (fonts, anti-aliasing, scaling), so a baseline from one browser or machine does not match screenshots from another and every comparison fails.

</details>

<details><summary>4. Name two things a test on an emulated phone cannot find.</summary>

Any two of: bugs in the real mobile browsers (Safari on iOS, Chrome on Android), real device performance, native-app features, camera or fingerprint, push notifications, calls and battery, app switching.

</details>

<details><summary>5. An axe scan of a page reports no violations. Is the page accessible?</summary>

Not necessarily: scans find only part of the problems (often estimated at about a third). Keyboard-only journeys, a screen reader, 200% zoom and a check that labels and messages make sense are still needed.

</details>

<details><summary>6. What does LCP measure, and what is a good value?</summary>

When the largest text or image is shown, the moment the page looks loaded. 2.5 seconds or less is good.

</details>

<details><summary>7. Why is Playwright not a load testing tool?</summary>

Each virtual user would be a real browser, which needs far more machine power than a load tool's lightweight requests, so the test would measure your test machines instead of the server. Use k6, Locust or JMeter for load, and Playwright for one user's experience.

</details>

<details><summary>8. Which percentile shows the response time 99% of requests beat?</summary>

P99.

</details>

<details><summary>9. Changing `/orders/1001` to `/orders/1002` shows another user's order. Which OWASP risk is this?</summary>

A01 Broken access control (also called IDOR, insecure direct object reference).

</details>

<details><summary>10. How do you check that a login cookie is protected?</summary>

Read `context.cookies()` and check the login cookie has `httpOnly` and `secure` set (and a suitable `sameSite`).

</details>

## 8. Interview questions with model answers

<details><summary>1. How do you test performance as a QA engineer?</summary>

Two levels. In the browser with Playwright: timing, LCP, page weight and slow-network tests with budgets on key pages, on every build. Under load with a tool such as k6, Locust or JMeter: load, stress, spike and soak tests against agreed targets using percentiles and error rates, in a production-like environment, while a Playwright test measures what one user experiences.

</details>

<details><summary>2. What security testing do you do as a QA engineer?</summary>

Basic checks aligned with the OWASP Top 10, many automated with Playwright: access control without login or as another user, injection and XSS payloads, security headers, cookie flags, session end at logout, error pages that leak details, HTTPS, and rate limiting. Deeper testing goes to security specialists with tools such as ZAP or Burp.

</details>

## 9. Phase 5 recap

1. Postman to explore; Playwright's `APIRequestContext` to automate API tests, with clients, fixtures and schemas.
2. API and UI together: set up fast, check what the user sees and what the server stored.
3. Visual tests with stable screenshots and baselines; mobile web with emulation and breakpoints.
4. Accessibility scans, keyboard journeys and ARIA snapshots make usability for everyone testable.
5. Performance budgets and security checks run in the same suite; load testing needs a load tool.

> 🧭 **Industry skills module for this point in the course:** [Module 3: Load Testing with Locust, JMeter and k6](../Industry-Skills-Modules/Module-3-Load-Testing-with-Locust-JMeter-and-k6.md): today's "load testing in one minute", done for real.
