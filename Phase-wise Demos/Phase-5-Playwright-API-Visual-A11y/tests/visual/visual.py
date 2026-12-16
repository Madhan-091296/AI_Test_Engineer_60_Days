"""Tiny visual-regression helper (Day 28): save a baseline once, then compare every run.

Playwright for TypeScript has this built in (expect(page).toHaveScreenshot()); in Python we compare the
PNGs ourselves with Pillow. Baselines are kept per browser, because each engine draws text differently.
"""
from pathlib import Path

import pytest
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2] / "visual"


def pixel_diff(baseline: Path, actual: Path, diff_out: Path) -> float:
    """Share of pixels that differ clearly (0.0 = identical). Saves a diff image with changes in red."""
    a, b = Image.open(baseline).convert("RGB"), Image.open(actual).convert("RGB")
    if a.size != b.size:
        return 1.0
    mask = ImageChops.difference(a, b).convert("L").point(lambda px: 255 if px > 30 else 0)
    changed = mask.histogram()[255]
    if changed:
        diff_out.parent.mkdir(parents=True, exist_ok=True)
        highlight = Image.new("RGB", a.size, (255, 0, 0))
        Image.composite(highlight, a.point(lambda px: px // 3 + 170), mask).save(diff_out)
    return changed / (a.size[0] * a.size[1])


def check_snapshot(png: bytes, name: str, browser_name: str, update: bool, tolerance: float = 0.01) -> float:
    baseline = ROOT / "baseline" / browser_name / f"{name}.png"
    actual = ROOT / "actual" / browser_name / f"{name}.png"
    actual.parent.mkdir(parents=True, exist_ok=True)
    actual.write_bytes(png)
    if update or not baseline.exists():
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_bytes(png)
        pytest.skip(f"Baseline saved: {baseline.relative_to(ROOT.parent)}. Run again to compare.")
    ratio = pixel_diff(baseline, actual, ROOT / "diff" / browser_name / f"{name}.png")
    assert ratio <= tolerance, (f"{ratio:.2%} of pixels changed (limit {tolerance:.0%}). "
                                f"Compare visual/baseline, visual/actual and visual/diff for '{name}'.")
    return ratio
