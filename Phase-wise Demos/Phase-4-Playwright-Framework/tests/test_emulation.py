"""Day 23: emulate the user's world: location, language, time zone, dark mode, clock, network, login box."""
import pytest
from playwright.sync_api import Browser, Error, Page, expect

pytestmark = pytest.mark.regression
PLAYGROUND = "https://the-internet.herokuapp.com"


def test_geolocation(browser: Browser):
    context = browser.new_context(geolocation={"latitude": 12.9716, "longitude": 77.5946},   # Bengaluru
                                  permissions=["geolocation"])                               # no pop-up
    page = context.new_page()
    page.goto(f"{PLAYGROUND}/geolocation")
    page.get_by_role("button", name="Where am I?").click()
    expect(page.locator("#lat-value")).to_have_text("12.9716")
    expect(page.locator("#long-value")).to_have_text("77.5946")
    context.close()


def test_locale_time_zone_and_dark_mode(browser: Browser):
    context = browser.new_context(locale="de-DE", timezone_id="Asia/Kolkata", color_scheme="dark")
    page = context.new_page()
    page.goto(PLAYGROUND)
    dark, language, zone, number = page.evaluate("""() => [
        matchMedia('(prefers-color-scheme: dark)').matches, navigator.language,
        Intl.DateTimeFormat().resolvedOptions().timeZone, (1234.5).toLocaleString()]""")
    assert dark is True and language == "de-DE"
    assert zone in ("Asia/Kolkata", "Asia/Calcutta")          # browsers use either name
    assert number == "1.234,5"                                # German number format
    context.close()


def test_fixed_clock(page: Page):
    """Test date-dependent features (offers, expiry, 'today') without waiting for the date."""
    page.clock.set_fixed_time("2026-12-31T23:59:00")
    page.goto(PLAYGROUND)
    assert page.evaluate("new Date().getFullYear()") == 2026


def test_offline_mode(page: Page):
    page.context.set_offline(True)
    with pytest.raises(Error, match="ERR_INTERNET_DISCONNECTED"):
        page.goto(PLAYGROUND)
    page.context.set_offline(False)
    page.goto(PLAYGROUND)
    expect(page.locator("h1")).to_have_text("Welcome to the-internet")


def test_http_basic_auth(browser: Browser):
    context = browser.new_context(http_credentials={"username": "admin", "password": "admin"})
    page = context.new_page()
    page.goto(f"{PLAYGROUND}/basic_auth")
    expect(page.get_by_text("Congratulations! You must have the proper credentials.")).to_be_visible()
    context.close()
