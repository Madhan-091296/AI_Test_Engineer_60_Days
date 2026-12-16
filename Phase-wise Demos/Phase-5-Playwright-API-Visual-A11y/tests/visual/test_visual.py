"""Day 28: visual regression. First run saves baselines (skipped); later runs compare.
Update baselines after an approved design change: pytest -m visual --update-snapshots"""
import pytest
from playwright.sync_api import Page

from tests.visual.visual import ROOT, check_snapshot, pixel_diff

pytestmark = pytest.mark.visual
ALL_IMAGES_LOADED = "() => Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)"


@pytest.fixture
def snapshot(request, browser_name):
    update = request.config.getoption("--update-snapshots")

    def _check(png: bytes, name: str, tolerance: float = 0.01):
        return check_snapshot(png, name, browser_name, update, tolerance)
    return _check


def stable_screenshot(page: Page, **options) -> bytes:
    """Remove the usual causes of noise: images still loading, animations, the blinking cursor, and
    content that changes by itself (the footer shows the current year, so it is masked)."""
    page.set_viewport_size({"width": 1280, "height": 800})
    page.wait_for_function(ALL_IMAGES_LOADED)        # a half-loaded image is a false alarm
    return page.screenshot(animations="disabled", caret="hide",
                           mask=[page.get_by_test_id("footer-copy")], **options)


def test_inventory_page(login, snapshot):
    page = login("standard_user")
    snapshot(stable_screenshot(page), "inventory")


def test_one_product_card(login, snapshot):
    page = login("standard_user")
    card = page.get_by_test_id("inventory-item").filter(has_text="Sauce Labs Backpack")
    snapshot(card.screenshot(animations="disabled"), "backpack-card")      # only this element


def test_visual_bugs_are_detected(login, browser_name):
    """visual_user has deliberate layout bugs and wrong images: the comparison must catch them."""
    baseline = ROOT / "baseline" / browser_name / "inventory.png"
    if not baseline.exists():
        pytest.skip("Run test_inventory_page first to create the baseline")
    page = login("visual_user")
    actual = ROOT / "actual" / browser_name / "inventory_visual_user.png"
    actual.parent.mkdir(parents=True, exist_ok=True)
    actual.write_bytes(stable_screenshot(page))
    ratio = pixel_diff(baseline, actual, ROOT / "diff" / browser_name / "inventory_visual_user.png")
    assert ratio > 0.01, f"Expected visible differences, but only {ratio:.2%} of pixels changed"
