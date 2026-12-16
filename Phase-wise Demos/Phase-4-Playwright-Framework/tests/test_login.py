"""Login with web-first assertions and CSV-driven negatives (Day 23)."""
import csv
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect

DATA = list(csv.DictReader(open(Path(__file__).resolve().parent.parent / "data" / "login_errors.csv",
                                newline="", encoding="utf-8")))


@pytest.mark.smoke
def test_valid_login(login_page):
    inventory = login_page.login("standard_user", "secret_sauce")
    expect(inventory.page).to_have_url(re.compile(r".*/inventory\.html"))
    expect(inventory.title).to_have_text("Products")
    expect(inventory.items).to_have_count(6)


@pytest.mark.regression
@pytest.mark.parametrize("row", DATA, ids=[r["case"] for r in DATA])
def test_login_errors(login_page, row):
    login_page.login(row["username"], row["password"])
    expect(login_page.error).to_contain_text(row["message"])
