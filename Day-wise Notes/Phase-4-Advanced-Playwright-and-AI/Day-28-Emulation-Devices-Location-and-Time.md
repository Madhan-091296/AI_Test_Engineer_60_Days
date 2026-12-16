# Day 28: Emulation: Devices, Location, Language and Time

AI Test Engineer Course · Phase 4: Advanced Playwright and AI-Assisted Automation

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Real users use different devices and languages, live in different time zones, allow or block their location, and lose their connection. Today you **emulate** all of that from a desktop: phones and tablets, location and permissions, language and time zone, dark mode, a slow or missing network, and the clock itself, so you can test "offer ends at midnight" without waiting for midnight.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Devices, the user's world (language, time zone, location, permissions, colour scheme), offline, HTTP authentication, the clock |
| Hands-on lab | 90 min | Five emulation tests on ShopEasy; an emulation pack on practice sites |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Emulate devices for one test or the whole suite.
2. Set language, time zone, location, permissions and colour scheme for a context.
3. Test what an app does when the connection drops and comes back.
4. Control the browser's clock to test time-dependent features.
5. Explain what emulation can and cannot test.

**Before you start.** Day 27 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A ride-hailing company's web app shows nearby cars from the user's location, prices in the local format, a night theme after sunset, and a "trip expired" message after 15 minutes. Testers in one office in Pune test all of it every night: location, language, time zone, colour scheme and a controllable clock are just options on a browser context.

## 1. Emulation: devices and screens

```python
iphone = playwright.devices["iPhone 13"]          # viewport, pixel ratio, user agent, touch
context = browser.new_context(**iphone)
context = browser.new_context(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True)
```

```bash
pytest --device "Pixel 7"                         # every test, from the command line
```

Day 38 goes deeper into mobile web testing and responsive layouts.

## 2. Emulation: the user's world

| What | Context option | Example use |
| --- | --- | --- |
| Language | `locale="de-DE"` | Number and date formats, translated text |
| Time zone | `timezone_id="Asia/Kolkata"` | "Today", order times, cut-off times |
| Location | `geolocation={"latitude": 12.97, "longitude": 77.59}` + `permissions=["geolocation"]` | Store finders, delivery areas, maps |
| Permissions | `permissions=["notifications", "clipboard-read"]` | Features that ask "Allow?" |
| Colour scheme | `color_scheme="dark"` | Dark mode styles |
| Reduced motion | `reduced_motion="reduce"` | Animations switched off for users who need it |
| JavaScript off | `java_script_enabled=False` | Pages that must work without scripts |
| Extra headers | `extra_http_headers={"X-Test-Run": "nightly"}` | Feature flags, tagging test traffic |
| Login box (HTTP basic auth) | `http_credentials={"username": "admin", "password": "admin"}` | Staging sites behind a password box |
| User agent | `user_agent="..."` | Rarely needed: devices set it for you |

Without `permissions=["geolocation"]`, the page's location request waits for a permission nobody grants. With it, the browser answers at once with your coordinates:

```python
def test_geolocation(browser):
    context = browser.new_context(geolocation={"latitude": 12.9716, "longitude": 77.5946},
                                  permissions=["geolocation"])
    page = context.new_page()
    page.goto("https://the-internet.herokuapp.com/geolocation")
    page.get_by_role("button", name="Where am I?").click()
    expect(page.locator("#lat-value")).to_have_text("12.9716")
    context.close()
```

Change them during a test: `context.set_geolocation({...})`, `context.grant_permissions([...])`, `context.clear_permissions()`, `context.set_offline(True)`.

### Offline

```python
import pytest
from playwright.sync_api import Error

page.context.set_offline(True)
with pytest.raises(Error, match="ERR_INTERNET_DISCONNECTED"):
    page.goto("https://the-internet.herokuapp.com")
page.context.set_offline(False)
```

Use it to test what an app shows when the connection drops in the middle of a form, and whether it recovers.

## 3. Controlling time: the clock

> 💡 **In plain words:** the clock API is a time machine for the browser: set it to 31 December or jump 15 minutes ahead, without waiting and without touching your computer's real clock.

Features that depend on the date or on waiting (offers that end at midnight, "session expires after 15 minutes", a countdown, "posted 3 days ago") are hard to test with the real clock. Playwright can control the page's clock:

```python
from datetime import datetime

page.clock.set_fixed_time(datetime(2026, 12, 31, 23, 59))   # Date.now() always returns this
page.goto(url)

page.clock.install(time=datetime(2026, 12, 31, 23, 40))      # time starts here, then runs on...
page.goto(url)
page.clock.fast_forward("15:00")                             # ...jump 15 minutes: timers fire
expect(page.get_by_text("Your session has expired")).to_be_visible()

page.clock.pause_at(datetime(2027, 1, 1, 0, 0))              # move on to an exact moment and stop
page.clock.run_for(2000)                                     # move 2 seconds, firing timers
```

Set or install the clock **before** `goto`, so the page's scripts see the fake time from the start. Installed time only moves forward: `pause_at` a moment that has already passed is an error.

## 4. Hands-on lab (90 min)

### Part A: Five emulation tests on ShopEasy (50 min)

Write a test for each, then compare with [course-labs/day28-emulation](../../Real-Time-Project/course-labs/day28-emulation/):

1. A fixed clock on 15 January 2030: the footer shows 2030 (ShopEasy's footer year comes from the browser's clock).
2. Offline: load the products, go offline, search: "We could not load products." appears; go online, click Try again: the result appears.
3. A Pixel 7: the menu is folded into a Menu button; tapping it shows the links.
4. Locale `hi-IN` and time zone Asia/Kolkata: the browser formats 123456.5 as "1,23,456.5", but ShopEasy still shows "Rs 1,299.00". Is that a bug? Discuss with your team (it is a product decision, not a test failure).
5. Dark mode: the browser reports `prefers-color-scheme: dark`. Does ShopEasy change its colours? (It does not: write it down as an observation.)

<details><summary>Answer: the five tests</summary>

```python
"""Day 28: emulate the user's world on ShopEasy. ShopEasy must run on http://127.0.0.1:8000."""
from datetime import datetime

from playwright.sync_api import Browser, expect


def test_fixed_clock_changes_the_footer_year(page):
    page.clock.set_fixed_time(datetime(2030, 1, 15, 10, 0))     # before goto: the page sees 2030 from the start
    page.goto("/products")
    expect(page.get_by_test_id("footer-copy")).to_contain_text("2030")


def test_offline_shows_the_error_and_retry_recovers(page):
    page.goto("/products")
    expect(page.get_by_test_id("product-card")).to_have_count(8)
    page.context.set_offline(True)                               # the connection drops
    page.get_by_label("Search products").fill("mouse")
    page.get_by_role("button", name="Search").click()
    expect(page.get_by_test_id("load-error")).to_be_visible()
    page.context.set_offline(False)                              # back online
    page.get_by_role("button", name="Try again").click()
    expect(page.get_by_test_id("product-name")).to_have_text(["Wireless Mouse"])


def test_phone_shows_a_menu_button(playwright, browser: Browser, base_url):
    context = browser.new_context(**playwright.devices["Pixel 7"], base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    expect(page.get_by_role("link", name="Help")).to_be_hidden()
    page.get_by_role("button", name="Menu").tap()
    expect(page.get_by_role("link", name="Help")).to_be_visible()
    context.close()


def test_indian_locale_and_time_zone(browser: Browser, base_url):
    """The browser formats numbers the Indian way (1,23,456.5), but ShopEasy always shows Rs 1,299.00:
    a question for the team, not a test failure."""
    context = browser.new_context(locale="hi-IN", timezone_id="Asia/Kolkata", base_url=base_url)
    page = context.new_page()
    page.goto("/products/10")
    language, zone, number = page.evaluate(
        "[navigator.language, Intl.DateTimeFormat().resolvedOptions().timeZone, (123456.5).toLocaleString()]")
    assert language == "hi-IN" and zone in ("Asia/Kolkata", "Asia/Calcutta") and number == "1,23,456.5"
    expect(page.get_by_test_id("product-price")).to_have_text("Rs 1,299.00")
    context.close()


def test_dark_mode_preference(browser: Browser, base_url):
    context = browser.new_context(color_scheme="dark", base_url=base_url)
    page = context.new_page()
    page.goto("/products")
    assert page.evaluate("matchMedia('(prefers-color-scheme: dark)').matches") is True
    context.close()
```

With `conftest.py` giving `base_url = "http://127.0.0.1:8000"`. Expected: 5 passed.

</details>

### Part B: An emulation pack on practice sites (30 min)

The [Phase 4 demo](../../Phase-wise%20Demos/Phase-4-Playwright-Framework/README.md) has model answers in `tests/test_emulation.py` for features ShopEasy does not have: geolocation on https://the-internet.herokuapp.com/geolocation (with and without permission), German number format, offline navigation, and a site behind an HTTP login box (`http_credentials`).

### Part C: Think like a tester (10 min)

For an app you know (food delivery, banking, travel), list five bugs that only these emulations could find. Example: "the delivery cut-off uses the server's time zone instead of the user's".

## 5. Assignment (due before Day 29)

1. Run your Day 24 framework's smoke tests with `--device "iPhone 13"` and fix anything that breaks only on the small screen.
2. Write a test with the clock API for a time-based rule: use ShopEasy's 14-day return window (hint: you cannot move the server's clock with `page.clock`; the real-time project uses a test-support API for that. Explain why).
3. Write down three things a real phone would find that emulation cannot.

## 6. Quiz

<details><summary>1. A geolocation test waits forever for the location. What is missing?</summary>

`permissions=["geolocation"]` on the context (or `grant_permissions`), so the browser shares the location without a prompt.

</details>

<details><summary>2. How do you test "session expires after 15 minutes" without waiting 15 minutes?</summary>

Install the clock before loading the page (`page.clock.install(...)`), then `page.clock.fast_forward("15:00")` and check the expiry message.

</details>

<details><summary>3. ShopEasy's footer showed 2030 after `page.clock.set_fixed_time(...)`. Why does the clock API not help to test the 14-day return window?</summary>

`page.clock` changes time only inside the browser. The return window is decided on the server, so the test needs a server-side way, such as ShopEasy's test-support API that marks an order as delivered N days ago.

</details>

<details><summary>4. What does `context.set_offline(True)` let you test?</summary>

What the app shows when the connection drops (an error and a retry, not a blank page) and whether it recovers when the connection returns.

</details>

## 7. Interview questions with model answers

<details><summary>1. What can Playwright emulate, and what can it not?</summary>

It emulates devices (viewport, pixel ratio, touch, user agent), locale, time zone, geolocation, permissions, colour scheme, reduced motion, offline mode and the browser's clock. It does not emulate real device hardware, native apps, real mobile performance, or the server's clock: those need real devices, device clouds or test-support hooks on the server.

</details>

<details><summary>2. How do you test date-dependent features?</summary>

For logic in the browser, control the page's clock with `page.clock`. For logic on the server, use test data or a test-support endpoint that sets dates (for example "delivered 15 days ago"). Never depend on today's real date.

</details>

## 8. Recap

1. Devices: `playwright.devices[...]` or `--device`; Day 38 goes deeper.
2. Language, time zone, location, permissions and colour scheme are context options.
3. Offline: test the error state and the recovery.
4. The clock API moves the browser's time; server time needs test data or hooks.
5. Emulation is fast and free, but it is not a real phone.
