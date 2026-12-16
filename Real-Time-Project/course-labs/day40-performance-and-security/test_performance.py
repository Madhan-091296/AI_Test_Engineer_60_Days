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
