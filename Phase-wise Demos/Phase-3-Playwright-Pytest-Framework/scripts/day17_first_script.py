"""Day 17: your first Playwright script, before Pytest. Run: python scripts/day17_first_script.py
Set HEADLESS=1 to hide the browser."""
import os

from playwright.sync_api import sync_playwright

with sync_playwright() as p:                       # starts Playwright; stops it at the end of the block
    browser = p.chromium.launch(headless=os.getenv("HEADLESS") == "1", slow_mo=300)
    page = browser.new_page()                      # a new tab in a fresh, private browser context
    page.goto("https://www.saucedemo.com")
    print("Title:", page.title())                  # Swag Labs
    print("URL:  ", page.url)
    page.screenshot(path="reports/day17-login-page.png")
    browser.close()
