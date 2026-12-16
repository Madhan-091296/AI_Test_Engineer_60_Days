"""Part 3: an action in the browser, checked in the database: the full path UI -> API -> DB."""
import re
import uuid

from playwright.sync_api import expect

from conftest import PASSWORD


def test_registering_in_the_browser_creates_one_user_row(page, shop, db):
    email = f"ui.{uuid.uuid4().hex[:8]}@shopeasy.test"
    page.goto(shop.url + "/register")
    page.get_by_label("Full name").fill("Ui Tester")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_label("Confirm password").fill(PASSWORD)
    page.get_by_role("button", name="Create account").click()
    expect(page).not_to_have_url(re.compile(r"/register$"))

    rows = db.all("SELECT name, role, locked FROM users WHERE email = ?", (email,))
    assert rows == [{"name": "Ui Tester", "role": "customer", "locked": 0}]
