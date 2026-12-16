"""Day 18 on the-internet.herokuapp.com: auto-waiting, dropdowns, checkboxes, dialogs, frames, tabs,
hover, drag and drop, uploads, downloads, keyboard, and Playwright's strict mode.
Notice what is missing: no sleeps and no explicit waits. Playwright waits before acting, expect() retries."""
import re

import pytest
from playwright.sync_api import Error, Page, expect

pytestmark = pytest.mark.playground


@pytest.fixture
def site(page: Page, config):
    def open_page(path: str) -> Page:
        page.goto(config["playground_url"] + path)
        return page
    return open_page


def test_auto_wait_for_element_that_appears_later(site):
    page = site("/dynamic_loading/2")              # "Hello World!" is added to the page about 5 s later
    page.get_by_role("button", name="Start").click()
    expect(page.locator("#finish")).to_have_text("Hello World!")      # retries until it appears


def test_wait_for_element_to_be_enabled(site):
    page = site("/dynamic_controls")
    text_box = page.locator("#input-example input")
    expect(text_box).to_be_disabled()
    page.get_by_role("button", name="Enable").click()
    expect(text_box).to_be_enabled()
    expect(page.locator("#message")).to_have_text("It's enabled!")
    text_box.fill("typed after it was enabled")


def test_dropdown(site):
    page = site("/dropdown")
    dropdown = page.locator("#dropdown")
    dropdown.select_option(label="Option 2")       # also value="2" or index=2
    expect(dropdown).to_have_value("2")


def test_checkboxes(site):
    page = site("/checkboxes")
    first, second = page.get_by_role("checkbox").nth(0), page.get_by_role("checkbox").nth(1)
    first.check()
    second.uncheck()
    expect(first).to_be_checked()
    expect(second).not_to_be_checked()


@pytest.mark.parametrize("button, answer, expected", [
    ("Click for JS Alert", None, "You successfully clicked an alert"),
    ("Click for JS Confirm", "dismiss", "You clicked: Cancel"),
    ("Click for JS Prompt", "Asha", "You entered: Asha"),
])
def test_dialogs(site, button, answer, expected):
    page = site("/javascript_alerts")
    seen = []

    def handle(dialog):
        seen.append(dialog.message)
        if answer == "dismiss":
            dialog.dismiss()
        else:
            dialog.accept(answer or "")              # the text goes into a prompt box

    page.once("dialog", handle)                      # register BEFORE the click that opens the dialog
    page.get_by_role("button", name=button).click()
    expect(page.locator("#result")).to_have_text(expected)
    assert seen, "no dialog was shown"


def test_nested_frames(site):
    page = site("/nested_frames")
    middle = page.frame_locator("frame[name='frame-top']").frame_locator("frame[name='frame-middle']")
    expect(middle.locator("#content")).to_have_text("MIDDLE")    # no switching in and out


def test_new_tab(site):
    page = site("/windows")
    with page.expect_popup() as popup_info:          # start listening, then click
        page.get_by_role("link", name="Click Here").click()
    new_tab = popup_info.value
    expect(new_tab.locator("h3")).to_have_text("New Window")
    new_tab.close()
    expect(page.locator("h3")).to_have_text("Opening a new window")   # the first tab is untouched


def test_hover_shows_caption(site):
    page = site("/hovers")
    first = page.locator(".figure").first
    first.hover()
    expect(first.get_by_role("heading", name="name: user1")).to_be_visible()


def test_drag_and_drop(site):
    page = site("/drag_and_drop")
    page.locator("#column-a").drag_to(page.locator("#column-b"))
    expect(page.locator("#column-a header")).to_have_text("B")


def test_upload_a_file(site):
    page = site("/upload")
    page.locator("#file-upload").set_input_files(
        {"name": "test-notes.txt", "mimeType": "text/plain", "buffer": b"made by Playwright"})
    page.get_by_role("button", name="Upload").click()
    expect(page.locator("#uploaded-files")).to_have_text("test-notes.txt")


def test_download_a_file(site, tmp_path):
    page = site("/download")
    with page.expect_download() as download_info:
        page.locator(".example a").first.click()
    download = download_info.value
    saved = tmp_path / download.suggested_filename
    download.save_as(saved)
    assert saved.exists() and saved.stat().st_size > 0


def test_keyboard(site):
    page = site("/key_presses")
    page.locator("#target").press("Tab")
    expect(page.locator("#result")).to_have_text("You entered: TAB")


def test_count_elements(site):
    page = site("/add_remove_elements/")
    for _ in range(3):
        page.get_by_role("button", name="Add Element").click()
    expect(page.get_by_role("button", name="Delete")).to_have_count(3)


def test_strict_mode_refuses_ambiguous_locator(site):
    """A locator used for an action must match exactly ONE element, or Playwright refuses to guess."""
    page = site("/checkboxes")
    with pytest.raises(Error, match=re.compile("strict mode violation")):
        page.get_by_role("checkbox").check(timeout=2000)     # two checkboxes match
