# Day 37: Visual Regression Testing

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Functional tests check that the right things happen; they do not notice that a button is white on white, a price overlaps an image, or the cart summary lost its border. Today you catch those with **visual regression**: screenshots compared with approved baselines. You learn to take stable screenshots, compare them, read diff images, choose a tolerance, and update baselines only on purpose.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Visual testing approaches, how visual regression works, stable screenshots, masks, comparing in Python, tolerance, baselines, hosted tools, AI for visual review |
| Hands-on lab | 105 min | Visual tests for ShopEasy's login page, a product card and the cart summary; prove the check catches a design change |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain visual regression testing and its sources of false alarms.
2. Take stable screenshots of pages and elements, masking content that changes.
3. Compare screenshots with baselines, read diff images, and choose a tolerance.
4. Keep baselines per browser and update them only after an approved change.
5. Use AI vision to explain differences, without letting it decide pass or fail.

**Before you start.** Day 36 done. `pip install pillow`. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A fashion retailer's release passes all 900 functional tests, then customers post screenshots: a CSS change made the sale prices grey on grey. A visual test of the product page would have caught it in seconds. Since then, every release runs visual checks of the 20 most important pages and components.

## 1. Visual testing

> 💡 **In plain words:** visual testing is a "spot the difference" game played by a computer: it compares today's screenshot with an approved one and highlights every changed pixel.

Functional tests check that a button exists; they do not notice that it is white on white, overlapping another element, or pushed off screen.

**Visual regression testing:** take screenshots, compare them with approved baselines, and flag differences.

| Approach | How | Problem |
| --- | --- | --- |
| Pixel comparison | Compare every pixel | False alarms from fonts, anti-aliasing, dynamic content (dates, ads) |
| Pixel comparison with tolerance and masking | Allow a small % difference; hide dynamic areas | Needs tuning |
| AI visual comparison (Applitools Eyes, Percy) | A model compares like a human: ignores rendering noise, flags meaningful layout and content changes | Paid tools; still needs human approval of changes |
| AI vision models (Claude, Gemini, GPT) | Ask "does this screenshot show any layout problems?" | Useful for exploratory checks; not deterministic enough to be the only gate |

## 2. How visual regression works

![Visual regression flow](../images/d30-visual-flow.svg)

1. **Baseline:** the first run saves an approved screenshot per page, element and browser.
2. **Actual:** every later run takes the same screenshot the same way.
3. **Compare:** count the pixels that differ clearly; allow a small tolerance for rendering noise.
4. **Diff image:** paint the changed pixels so a person sees what moved.
5. **Decide:** a bug (fix the product) or an approved design change (update the baseline on purpose).

## 3. Stable screenshots with Playwright

Most false alarms come from the screenshot, not the comparison. Remove noise before you compare:

```python
page.set_viewport_size({"width": 1280, "height": 800})    # same size every time
png = page.screenshot(
    full_page=False,                          # True: the whole scrollable page
    animations="disabled",                    # finish CSS animations and transitions
    caret="hide",                             # no blinking text cursor
    mask=[page.get_by_test_id("footer-copy"),  # boxes over content that changes by itself:
          page.locator(".ad-banner")],         # dates, years, ads, random recommendations
    mask_color="#FF00FF",
    style=".live-chat-widget { display: none !important; }",   # hide with CSS just for the shot
)
card_png = page.get_by_test_id("product-card").first.screenshot()      # one element only
clip_png = page.screenshot(clip={"x": 0, "y": 0, "width": 600, "height": 200})   # one area
```

More noise you control:

- **Images still loading:** under load, an image may be half drawn when the screenshot is taken. This happened while building the demo: the test failed only when run in parallel, and the diff showed the last two product images in red. Wait until every image has loaded first:

```python
page.wait_for_function("() => Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)")
```
- **Data:** use fixed test data (mock the API, Day 29) so products, names and prices are the same every run.
- **People:** mask anything that differs per test user, such as ShopEasy's "Hi, Lab" greeting.
- **Time:** fix the clock (`page.clock.set_fixed_time`, Day 28) for anything showing dates.
- **Machine:** fonts and screen scaling differ between Windows, macOS and Linux, and every browser draws text differently. Keep baselines **per browser**, create them on the machine that runs the tests, and in CI use the same Docker image every time (Day 54).

## 4. Comparing screenshots in Python

Playwright for TypeScript has this built in (`expect(page).toHaveScreenshot()`, [Module 4](../Industry-Skills-Modules/Module-4-Playwright-with-TypeScript.md)). In Python you compare PNG files with a small helper using Pillow, and you see exactly how the comparison works:

```python
"""Day 37: visual regression on ShopEasy. The first run saves baselines (skipped); later runs compare.
After an APPROVED design change: pytest --update-snapshots"""
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from playwright.sync_api import Page, expect

ROOT = Path(__file__).resolve().parent / "visual"
ALL_IMAGES_LOADED = "() => Array.from(document.images).every(i => i.complete)"


def compare(png: bytes, name: str, browser_name: str, update: bool, tolerance: float = 0.001) -> None:
    # 0.1% of the pixels. With 0.5% this file's last test FAILED to catch a restyled button: on a
    # 1280 x 800 page the button is only about 0.3% of the pixels. Too much tolerance hides real changes.
    baseline = ROOT / "baseline" / browser_name / f"{name}.png"
    actual = ROOT / "actual" / browser_name / f"{name}.png"
    actual.parent.mkdir(parents=True, exist_ok=True)
    actual.write_bytes(png)
    if update or not baseline.exists():
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_bytes(png)
        pytest.skip(f"baseline saved: {baseline.name}; run again to compare")
    a, b = Image.open(baseline).convert("RGB"), Image.open(actual).convert("RGB")
    assert a.size == b.size, f"size changed from {a.size} to {b.size}"
    mask = ImageChops.difference(a, b).convert("L").point(lambda p: 255 if p > 30 else 0)
    ratio = mask.histogram()[255] / (a.size[0] * a.size[1])
    if ratio:
        diff = ROOT / "diff" / browser_name / f"{name}.png"
        diff.parent.mkdir(parents=True, exist_ok=True)
        Image.composite(Image.new("RGB", a.size, (255, 0, 0)), a, mask).save(diff)   # changes in red
    assert ratio <= tolerance, f"{ratio:.2%} of pixels changed; see visual/diff/{browser_name}/{name}.png"


@pytest.fixture
def snapshot(request, browser_name):
    return lambda png, name: compare(png, name, browser_name, request.config.getoption("--update-snapshots"))


def stable(page: Page, target=None) -> bytes:
    page.set_viewport_size({"width": 1280, "height": 800})
    page.wait_for_function(ALL_IMAGES_LOADED)
    return (target or page).screenshot(animations="disabled", caret="hide",
                                       mask=[page.get_by_test_id("footer-copy"),     # the year changes
                                             page.get_by_test_id("user-name")])       # every test has a new customer


def test_login_page(page, snapshot):
    page.goto("/login")
    snapshot(stable(page), "login")


def test_product_card(page, snapshot):
    page.goto("/products")
    card = page.get_by_test_id("product-card").filter(has_text="Clean Code")
    expect(card).to_be_visible()
    snapshot(stable(page, card), "card-clean-code")                      # one element only


def test_cart_summary(customer_page, snapshot):
    customer_page.request.post("/api/cart/items", data={"product_id": 1, "quantity": 2})
    customer_page.goto("/cart")
    summary = customer_page.locator(".summary")
    expect(customer_page.get_by_test_id("summary-total")).to_have_text("Rs 1,598.00")
    snapshot(stable(customer_page, summary), "cart-summary")


def test_a_design_change_is_caught(page, snapshot, browser_name):
    """Prove the check works: change the button colour with CSS and compare with the login baseline."""
    if not (ROOT / "baseline" / browser_name / "login.png").exists():
        pytest.skip("run test_login_page first")
    page.goto("/login")
    page.add_style_tag(content="button.primary { background: #c2185b !important; }")
    with pytest.raises(AssertionError, match="pixels changed"):
        compare(stable(page), "login", browser_name, update=False)
```

With `conftest.py` registering the `--update-snapshots` option:

```python
def pytest_addoption(parser):
    parser.addoption("--update-snapshots", action="store_true", help="save new visual baselines")
```

```bash
pytest                       # first run: baselines saved (tests skipped)
pytest                       # later runs: compare
pytest --update-snapshots    # after an APPROVED design change
```

### Tolerance: how much change is allowed?

Read the comment above `compare`: with a tolerance of 0.5%, the last test **failed to catch** a restyled Log in button, because on a 1280 x 800 page the button is only about 0.3% of the pixels. Lessons:

- Too much tolerance hides real changes; too little gives false alarms from rendering noise.
- **Compare components, not just whole pages**: in an element screenshot (a product card, the cart summary), a small change is a big share of the pixels.
- Always prove a visual test can fail (the last test changes the CSS on purpose).

When a visual test fails, open three images side by side: `visual/baseline/...`, `visual/actual/...` and `visual/diff/...`, where changed pixels are red. Commit baselines so the whole team compares with the same images, and review baseline changes like any code change. Baselines depend on the machine (fonts, scaling) and the browser: make them where the tests run, and in CI in the same container every time (Day 54).

**Hosted visual tools** (Percy, Applitools Eyes, Argos, Chromatic) store baselines for you, show diffs in a web page for approval, and some use AI to ignore rendering noise.

## 5. AI for visual review

AI vision models (Claude, Gemini, GPT) can look at screenshots:

- **Explain a diff:** upload the baseline and the actual image: "List every visible difference between these two screenshots of a product page, and say which could confuse a shopper."
- **Exploratory checks:** "Does this mobile screenshot have overlapping text, cut-off buttons or unreadable contrast?"

Useful for triage and exploration; not deterministic enough to be the only gate. The pixel comparison decides pass or fail, and a person approves baseline changes.

## 6. Hands-on lab (105 min)

### Part A: Three visual tests (60 min)

On ShopEasy, write visual tests for:

1. The login page (whole page), masking the footer's year.
2. The "Clean Code" product card (an element screenshot).
3. The cart summary with two mice in the cart (set up through the API), masking the greeting.

Run twice: baselines first, then a comparison. Then open the baseline images: do they show exactly what you expected?

### Part B: Prove it can fail (25 min)

Add a test that changes the Log in button's colour with `page.add_style_tag(...)` and checks the comparison fails. Try it with tolerance 0.5% and 0.1%: what happens, and why?

### Part C: Compare (20 min)

Compare your tests with [course-labs/day37-visual](../../Real-Time-Project/course-labs/day37-visual/) (first run: 1 passed, 3 skipped; later runs: 4 passed). The [Phase 5 demo](../../Phase-wise%20Demos/Phase-5-Playwright-API-Visual-A11y/README.md) has another example: it catches the deliberate layout bugs of Sauce Demo's `visual_user`.

## 7. Assignment (due before Day 38)

1. Add a visual test for the checkout form at phone size (iPhone 13) with masks where needed.
2. Write a "visual baseline policy" for your team: who approves changes, where baselines are made, how they are updated.
3. Upload a baseline and a changed screenshot to an AI with vision and compare its list of differences with the diff image.

## 8. Quiz

<details><summary>1. Name three causes of false alarms in visual tests.</summary>

Any three of: dynamic content (dates, ads, random data), animations, the text cursor, different fonts or screen scaling between machines, different browsers, different viewport sizes.

</details>

<details><summary>2. What does `mask=[locator]` do in `page.screenshot`?</summary>

Draws a solid box over those elements, so content that changes by itself does not cause differences.

</details>

<details><summary>3. Why keep baselines per browser?</summary>

Each browser engine draws text and shapes slightly differently, so a Chromium baseline does not match a WebKit screenshot.

</details>

<details><summary>4. When should you update a baseline?</summary>

Only after a person has reviewed the difference and approved it as an intended design change.

</details>

<details><summary>5. Why did a 0.5% tolerance miss a restyled button?</summary>

The button was only about 0.3% of the page's pixels. Compare components as well as pages, choose the tolerance carefully, and prove every visual test can fail.

</details>

## 9. Interview questions with model answers

<details><summary>1. How do you do visual testing, and how do you avoid false alarms?</summary>

Screenshots of key pages and components compared with approved baselines, with a small tolerance. I make screenshots stable: fixed viewport, animations disabled, cursor hidden, dynamic content masked, fixed data and clock, baselines per browser created in the same CI container. Diffs are reviewed by a person; baselines are updated only for approved changes.

</details>

<details><summary>2. A visual test passes on your laptop and fails in CI on every run. What is happening?</summary>

Almost always a different environment, not a bug: fonts, screen scaling or the browser build differ between the laptop and the CI machine, so every screenshot differs slightly. Create the baselines in the same container image CI uses (Day 54) and keep them per browser. Open the diff image first to confirm the changes are rendering noise (text edges) rather than a real layout change.

</details>

## 10. Recap

1. Visual tests catch what functional tests cannot see: layout, colour, wrong images.
2. Stable screenshots (viewport, animations, cursor, masks, data, images loaded) prevent most false alarms.
3. Compare components as well as pages; choose the tolerance; prove the test can fail.
4. Baselines per browser and machine; update only after approval.
5. AI vision explains differences; the comparison decides.
