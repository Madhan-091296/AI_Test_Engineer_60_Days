"""REQ-PROF: profile photo upload (file type and size rules)."""
import pytest
from playwright.sync_api import expect

from framework.pages.profile_page import ProfilePage

pytestmark = pytest.mark.ui
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 200       # a tiny file with a PNG signature


def test_upload_a_photo(customer_page, customer):
    profile = ProfilePage(customer_page).open()
    expect(profile.page.get_by_test_id("profile-email")).to_have_text(customer.email)
    profile.upload({"name": "me.png", "mimeType": "image/png", "buffer": PNG})
    expect(profile.message).to_have_text("Profile photo updated.")
    expect(profile.avatar).to_have_attribute("alt", f"Profile photo of {customer.name}")


@pytest.mark.parametrize("file, message", [
    ({"name": "notes.txt", "mimeType": "text/plain", "buffer": b"hello"}, "Upload a PNG or JPG image."),
    ({"name": "huge.png", "mimeType": "image/png", "buffer": PNG + b"\x00" * (1024 * 1024)}, "The image must be 1 MB or smaller."),
], ids=["wrong_type", "too_large"])
def test_upload_rules(customer_page, file, message):
    profile = ProfilePage(customer_page).open().upload(file)
    expect(profile.message).to_have_text(message)
