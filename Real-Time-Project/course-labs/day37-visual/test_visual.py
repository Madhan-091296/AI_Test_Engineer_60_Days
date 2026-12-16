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
