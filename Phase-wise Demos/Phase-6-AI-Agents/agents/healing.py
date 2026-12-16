"""Day 33: self-healing locator with an LLM fallback, verification and a review log.
Demo:  python -m agents.healing
"""
import json
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel

from agents.browser_tools import LIST_ELEMENTS_JS
from common.llm import MODEL, client

HEAL_LOG = Path("reports/healing_log.txt")


class Heal(BaseModel):
    locator: str        # "" when no element matches the description
    label: str          # visible label of the chosen element
    reason: str


def verify_heal(page, heal: Heal, description: str) -> bool:
    """A heal is accepted only if it matches exactly one element whose label relates to the description."""
    if not heal.locator or page.locator(heal.locator).count() != 1:
        return False
    words = {w for w in description.lower().split() if len(w) > 2}
    return any(w in heal.label.lower() for w in words)


def healing_click(page, locator: str, description: str):
    try:
        page.locator(locator).click(timeout=3000)
        return
    except Exception:  # noqa: BLE001 - any failure triggers the heal attempt
        pass
    elements = page.evaluate(LIST_ELEMENTS_JS)
    response = client().messages.parse(
        model=MODEL, max_tokens=4000, output_format=Heal,
        messages=[{"role": "user", "content":
                   f"The locator {locator!r} for '{description}' no longer works. From this list, pick the "
                   f"element that is '{description}'. If none matches, return an empty locator.\n"
                   f"{json.dumps(elements)}"}],
    )
    heal = response.parsed_output
    if heal is None or not verify_heal(page, heal, description):
        raise AssertionError(f"Could not heal {locator!r} for '{description}' (suggestion: {heal})")
    HEAL_LOG.parent.mkdir(exist_ok=True)
    with open(HEAL_LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} HEALED {locator!r} -> {heal.locator!r} "
                f"('{description}'): {heal.reason}\n")
    page.locator(heal.locator).click()


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.saucedemo.com")
        page.fill("#user-name", "standard_user")
        page.fill("#password", "secret_sauce")
        healing_click(page, "#btn-login", "Login button")          # real id is login-button
        print("After heal, URL is", page.url)
        try:
            healing_click(page, "#forgot", "Forgot password link")  # does not exist: must raise
        except AssertionError as error:
            print("Correctly refused:", error)
        browser.close()
    print(f"Review the heals in {HEAL_LOG}")
