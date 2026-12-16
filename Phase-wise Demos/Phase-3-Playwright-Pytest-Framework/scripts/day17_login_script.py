"""Day 17: a script that logs in, adds two products and CHECKS the results.
Run: python scripts/day17_login_script.py   (a failed check stops the script with AssertionError)"""
import os
import re

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=os.getenv("HEADLESS") == "1", slow_mo=200)
    page = browser.new_page()
    page.goto("https://www.saucedemo.com")

    # 1. Valid login: find elements the way a user sees them
    page.get_by_placeholder("Username").fill("standard_user")
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url(re.compile(r"/inventory\.html$"))
    expect(page.locator(".title")).to_have_text("Products")
    print("PASS: valid login")

    # 2. Add two products and check the badge and the cart
    page.locator("#add-to-cart-sauce-labs-backpack").click()
    page.locator("#add-to-cart-sauce-labs-bike-light").click()
    expect(page.locator(".shopping_cart_badge")).to_have_text("2")
    page.locator(".shopping_cart_link").click()
    names = page.locator(".inventory_item_name").all_inner_texts()
    assert names == ["Sauce Labs Backpack", "Sauce Labs Bike Light"], names
    print("PASS: add to cart ->", names)

    browser.close()
