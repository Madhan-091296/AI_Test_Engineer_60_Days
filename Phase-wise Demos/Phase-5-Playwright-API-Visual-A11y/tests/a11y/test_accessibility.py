"""Day 29: accessibility. An automated axe-core scan, a keyboard-only journey, and an ARIA snapshot
that checks what a screen reader announces. Saves readable reports to reports/."""
from pathlib import Path

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.a11y
REPORTS = Path(__file__).resolve().parents[2] / "reports"
WCAG_TAGS = {"wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"}
axe = Axe()


def scan(page: Page, name: str) -> tuple[list[str], list[str]]:
    """Return (WCAG A/AA rule ids violated, best-practice rule ids violated)."""
    results = axe.run(page)
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / f"a11y-{name}.txt").write_text(results.generate_report(), encoding="utf-8")
    violations = results.response["violations"]
    wcag = [v["id"] for v in violations if WCAG_TAGS & set(v["tags"])]
    return wcag, [v["id"] for v in violations if v["id"] not in wcag]


def test_login_page_meets_wcag_a_and_aa(page: Page):
    """Gate on WCAG A/AA rules; best-practice findings are printed for the report, not failed."""
    page.goto("https://www.saucedemo.com")
    wcag, best_practice = scan(page, "login")
    print(f"Best-practice findings to report: {best_practice}")
    assert not wcag, f"WCAG A/AA violations: {wcag}; details in reports/a11y-login.txt"


def test_products_page_meets_wcag_a_and_aa(login):
    wcag, best_practice = scan(login("standard_user"), "products")
    print(f"Best-practice findings to report: {best_practice}")
    assert not wcag, f"WCAG A/AA violations: {wcag}; details in reports/a11y-products.txt"


def test_keyboard_only_login(page: Page):
    """Can a keyboard user log in without a mouse? Tab moves focus; Enter submits."""
    page.goto("https://www.saucedemo.com")
    page.keyboard.press("Tab")
    expect(page.get_by_placeholder("Username")).to_be_focused()
    page.keyboard.type("standard_user")
    page.keyboard.press("Tab")
    expect(page.get_by_placeholder("Password")).to_be_focused()
    page.keyboard.type("secret_sauce")
    page.keyboard.press("Enter")
    expect(page.get_by_test_id("title")).to_have_text("Products")


def test_login_form_as_a_screen_reader_hears_it(page: Page):
    """An ARIA snapshot is the page's accessibility tree as text: roles and accessible names.
    If a developer removes a label, the name disappears and this test fails."""
    page.goto("https://www.saucedemo.com")
    expect(page.locator("form")).to_match_aria_snapshot("""
        - form "Login":
          - textbox "Username"
          - textbox "Password"
          - button "Login"
    """)
