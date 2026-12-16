"""Day 29: security checks a tester can automate with Playwright (only on sites you may test).
The findings PASS while the weakness exists, so the suite records it; report each one."""
import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.security
SAUCE = "https://www.saucedemo.com"
SECURITY_HEADERS = ["strict-transport-security", "content-security-policy",
                    "x-content-type-options", "x-frame-options"]


def test_pages_are_served_over_https(page: Page):
    page.goto(SAUCE)
    assert page.url.startswith("https://")


def test_products_page_needs_login(page: Page):
    """A01 Broken access control: open a protected page directly, without logging in."""
    page.goto(SAUCE + "/inventory.html")
    expect(page.get_by_test_id("error")).to_contain_text("when you are logged in")
    expect(page.get_by_test_id("inventory-item")).to_have_count(0)


def test_script_in_a_form_field_is_not_run(login):
    """A03 Injection (XSS): a script typed as a name must be shown as text, never run."""
    page = login("standard_user")
    dialogs = []
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
    page.get_by_test_id("inventory-item").filter(has_text="Sauce Labs Backpack") \
        .get_by_role("button", name="Add to cart").click()
    page.get_by_test_id("shopping-cart-link").click()
    page.get_by_role("button", name="Checkout").click()
    page.get_by_placeholder("First Name").fill("<img src=x onerror=alert('xss')>")
    page.get_by_placeholder("Last Name").fill("<script>alert('xss')</script>")
    page.get_by_placeholder("Zip/Postal Code").fill("560001")
    page.get_by_role("button", name="Continue").click()
    page.get_by_role("button", name="Finish").click()
    expect(page.get_by_test_id("complete-header")).to_be_visible()
    assert dialogs == [], f"script ran: {dialogs}"


@pytest.mark.finding
def test_finding_security_headers_missing(playwright):
    """A05 Security misconfiguration: the site sends none of the usual protective headers."""
    request = playwright.request.new_context()
    headers = request.get(SAUCE).headers
    request.dispose()
    missing = [h for h in SECURITY_HEADERS if h not in headers]
    assert missing == SECURITY_HEADERS, f"some headers were added, update this finding: {missing}"


@pytest.mark.finding
def test_finding_session_cookie_not_protected(login):
    """A07 Authentication: the login cookie can be read by JavaScript (no HttpOnly) and sent without
    HTTPS (no Secure), so an XSS bug could steal it."""
    page = login("standard_user")
    cookie = next(c for c in page.context.cookies() if c["name"] == "session-username")
    assert cookie["httpOnly"] is False and cookie["secure"] is False
