"""Application explorer (Module 4): opens the live app with Playwright and records the real elements on each
page into the app profile. No AI involved: plain, repeatable automation.

Run:  python -m copilot.cli explore            (uses COPILOT_APP, default saucedemo)
      python -m copilot.cli explore todomvc
"""
from urllib.parse import urlparse

from copilot.app_profile import load_profile, save_profile

# Interactive elements plus anything with a test id or a heading: what tests click, fill and assert on.
CAPTURE_JS = """
() => {
  const seen = new Set(), out = [];
  const els = document.querySelectorAll('a, button, input, select, textarea, [data-test], [data-testid], h1, h2, h3, [role=button]');
  for (const e of els) {
    if (e.offsetParent === null && e.tagName !== 'INPUT') continue;          // skip hidden elements
    const dt = e.getAttribute('data-test') || e.getAttribute('data-testid');
    const attr = e.getAttribute('data-test') ? 'data-test' : 'data-testid';
    let locator;
    if (dt) locator = `[${attr}="${dt}"]`;
    else if (e.id) locator = `#${e.id}`;
    else if (e.getAttribute('placeholder')) locator = `${e.tagName.toLowerCase()}[placeholder="${e.getAttribute('placeholder')}"]`;
    else if (e.className && typeof e.className === 'string' && e.className.trim())
      locator = `${e.tagName.toLowerCase()}.${e.className.trim().split(/\\s+/)[0]}`;
    else continue;                                                          // no stable locator: leave it out
    if (seen.has(locator)) continue;
    seen.add(locator);
    const label = (e.getAttribute('aria-label') || e.innerText || e.value || e.getAttribute('placeholder') || '')
                    .trim().replace(/\\s+/g, ' ').slice(0, 50);
    out.push({locator, tag: e.tagName.toLowerCase() + (e.type && e.tagName === 'INPUT' ? `[${e.type}]` : ''), label});
    if (out.length >= 80) break;
  }
  return out;
}
"""


def _run_steps(page, steps):
    for s in steps:
        target = page.locator(s["locator"]).first
        if s["action"] == "click":
            target.click(timeout=10_000)
        elif s["action"] == "fill":
            target.fill(s["value"], timeout=10_000)
        elif s["action"] == "press":
            target.press(s["value"], timeout=10_000)
        page.wait_for_load_state()


def _check_host(url: str, profile: dict):
    if urlparse(url).hostname not in profile["allowed_hosts"]:
        raise ValueError(f"{url} is outside the profile's allowed hosts {profile['allowed_hosts']}")


def explore(name: str | None = None, headless: bool = True) -> dict:
    """Visit the start page (before login), log in, then visit every explore path; save the element map."""
    from playwright.sync_api import sync_playwright

    profile = load_profile(name)
    base = profile["base_url"].rstrip("/")
    pages = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        _check_host(base, profile)
        page.goto(base)
        if profile.get("explore_before_login") and profile.get("login_steps"):
            pages["/ (before login)"] = page.evaluate(CAPTURE_JS)
        _run_steps(page, profile.get("login_steps", []))
        for path in profile.get("explore_paths", []):
            url = base + path
            _check_host(url, profile)
            page.goto(url)
            page.wait_for_load_state()
            _run_steps(page, profile.get("setup_steps", []))
            # states that only appear after an action (error messages, menus): explore states, not just pages
            _run_steps(page, profile.get("path_steps", {}).get(path, []))
            pages[path] = page.evaluate(CAPTURE_JS)
        browser.close()
    profile["pages"] = pages
    save_profile(profile)
    return profile
