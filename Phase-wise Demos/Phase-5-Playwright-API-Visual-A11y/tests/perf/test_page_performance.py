"""Day 29: front-end performance with Playwright. Measure what ONE user experiences in a real browser
(load time, Largest Contentful Paint, page weight) and fail when a budget is broken.
Load testing (hundreds of users) needs a load tool such as k6, Locust or JMeter: see the Day 29 notes."""
import time

import pytest
from playwright.sync_api import Browser, Page

pytestmark = pytest.mark.perf
SAUCE = "https://www.saucedemo.com"
BUDGET = {"load_ms": 5000, "lcp_ms": 4000, "page_kb": 1500, "requests": 40}   # agree these with the team

NAVIGATION_TIMING = """() => {
  const n = performance.getEntriesByType('navigation')[0];
  return {ttfb: n.responseStart, dom_ready: n.domContentLoadedEventEnd, load: n.loadEventEnd};
}"""
LARGEST_CONTENTFUL_PAINT = """() => new Promise(resolve => new PerformanceObserver(list => {
  const entries = list.getEntries();
  resolve(entries[entries.length - 1].startTime);
}).observe({type: 'largest-contentful-paint', buffered: true}))"""


def test_login_page_meets_timing_budget(page: Page):
    page.goto(SAUCE, wait_until="load")
    timing = page.evaluate(NAVIGATION_TIMING)
    print(f"TTFB {timing['ttfb']:.0f} ms, DOM ready {timing['dom_ready']:.0f} ms, load {timing['load']:.0f} ms")
    assert timing["load"] < BUDGET["load_ms"], timing


@pytest.mark.only_browser("chromium")          # Largest Contentful Paint is reported by Chromium
def test_largest_contentful_paint(page: Page):
    page.goto(SAUCE, wait_until="load")
    lcp = page.evaluate(LARGEST_CONTENTFUL_PAINT)
    print(f"LCP {lcp:.0f} ms (good: 2500 or less; poor: over 4000)")
    assert lcp < BUDGET["lcp_ms"]


@pytest.mark.only_browser("chromium")          # request sizes are reported fully by Chromium
def test_page_weight_and_request_count(page: Page):
    sizes = []
    page.on("requestfinished", lambda request: sizes.append(request.sizes()["responseBodySize"]))
    page.goto(SAUCE, wait_until="networkidle")
    total_kb = sum(sizes) / 1024
    print(f"{len(sizes)} requests, {total_kb:.0f} KB")
    assert total_kb < BUDGET["page_kb"] and len(sizes) < BUDGET["requests"]


@pytest.mark.only_browser("chromium")          # network throttling uses the Chrome DevTools Protocol
def test_slow_network_makes_the_page_slower(browser: Browser):
    """Emulate a slow mobile network (400 ms latency, 400 kbit/s) and compare with a normal load."""
    def load_time(throttle: bool) -> float:
        context = browser.new_context()        # fresh context: empty cache, so both loads are fair
        page = context.new_page()
        if throttle:
            cdp = context.new_cdp_session(page)
            cdp.send("Network.enable")
            cdp.send("Network.emulateNetworkConditions", {
                "offline": False, "latency": 400,
                "downloadThroughput": 400 * 1024 / 8, "uploadThroughput": 400 * 1024 / 8})
        page.goto(SAUCE, wait_until="load")
        load = page.evaluate(NAVIGATION_TIMING)["load"]
        context.close()
        return load

    normal, slow = load_time(False), load_time(True)
    print(f"normal {normal:.0f} ms, slow network {slow:.0f} ms")
    assert slow > normal


@pytest.mark.finding
def test_finding_performance_glitch_user_logs_in_slowly(login):
    """Sauce Demo's performance_glitch_user is slow on purpose. Measure what the user waits for:
    from clicking Login until the products are shown."""
    def login_seconds(user: str) -> float:
        start = time.perf_counter()
        login(user, timeout=20_000)                       # returns when the 6 products are shown
        return time.perf_counter() - start

    normal, glitch = login_seconds("standard_user"), login_seconds("performance_glitch_user")
    print(f"standard_user {normal:.1f} s, performance_glitch_user {glitch:.1f} s")
    assert glitch > normal + 2, f"glitch user {glitch:.1f} s vs {normal:.1f} s: no longer clearly slower, update this finding"
