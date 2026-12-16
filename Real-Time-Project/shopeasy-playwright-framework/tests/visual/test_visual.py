"""Visual regression: compare screenshots with approved baselines (first run creates them).
Baselines are per browser and per machine: create them where the tests run (in CI, the same container)."""
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from playwright.sync_api import expect

from framework.pages.login_page import LoginPage
from framework.pages.product_page import ProductPage

pytestmark = pytest.mark.visual
ROOT = Path(__file__).resolve().parents[2] / "visual"
ALL_IMAGES_LOADED = "() => Array.from(document.images).every(i => i.complete)"


@pytest.fixture
def snapshot(request, browser_name):
    update = request.config.getoption("--update-snapshots")

    def check(png: bytes, name: str, tolerance: float = 0.005):
        baseline, actual = ROOT / "baseline" / browser_name / f"{name}.png", ROOT / "actual" / browser_name / f"{name}.png"
        actual.parent.mkdir(parents=True, exist_ok=True)
        actual.write_bytes(png)
        if update or not baseline.exists():
            baseline.parent.mkdir(parents=True, exist_ok=True)
            baseline.write_bytes(png)
            pytest.skip(f"baseline saved: {baseline.name}")
        a, b = Image.open(baseline).convert("RGB"), Image.open(actual).convert("RGB")
        assert a.size == b.size, f"size changed: {a.size} -> {b.size}"
        mask = ImageChops.difference(a, b).convert("L").point(lambda p: 255 if p > 30 else 0)
        ratio = mask.histogram()[255] / (a.size[0] * a.size[1])
        if ratio:
            diff = ROOT / "diff" / browser_name / f"{name}.png"
            diff.parent.mkdir(parents=True, exist_ok=True)
            Image.composite(Image.new("RGB", a.size, (255, 0, 0)), a, mask).save(diff)
        assert ratio <= tolerance, f"{ratio:.2%} of pixels changed; see visual/diff/{browser_name}/{name}.png"
    return check


def stable(page, locator=None, **options) -> bytes:
    page.set_viewport_size({"width": 1280, "height": 800})
    page.wait_for_function(ALL_IMAGES_LOADED)
    target = locator or page
    return target.screenshot(animations="disabled", caret="hide",
                             mask=[page.get_by_test_id("footer-copy")], **options)   # the year changes


def test_login_page(page, snapshot):
    LoginPage(page).open()
    snapshot(stable(page), "login")


def test_product_detail(page, snapshot):
    details = ProductPage(page).open_id(5)
    expect(details.reviews).to_have_count(1)
    snapshot(stable(page, page.locator("main")), "product-clean-code")
