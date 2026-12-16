"""Any-application support: profiles, prompt values for code generation, extra code checks. No browser, no AI."""
import pytest

from copilot import app_profile, testgen

pytestmark = pytest.mark.unit


def test_saucedemo_profile_has_a_live_element_map():
    profile = app_profile.load_profile("saucedemo")
    assert profile["allowed_hosts"] == ["www.saucedemo.com"]
    locators = {e["locator"] for e in profile["pages"]["/checkout-step-one.html"]}
    assert {'[data-test="postalCode"]', '[data-test="error"]'} <= locators     # error captured via path_steps


def test_codegen_prompt_uses_the_profile_not_hard_coded_locators():
    values = testgen.codegen_values(app_profile.load_profile("todomvc"))
    assert values["base_url"] == "https://demo.playwright.dev/todomvc"
    assert 'input[placeholder="What needs to be done?"]' in values["app_map"]
    assert "(no login needed)" in values["login_steps"]


def test_login_steps_become_playwright_code():
    code = app_profile.steps_as_code([{"action": "fill", "locator": "#user-name", "value": "standard_user"},
                                      {"action": "click", "locator": "#login-button"}])
    assert "page.locator('#user-name').fill('standard_user')" in code and "page.locator('#login-button').click()" in code
    with pytest.raises(ValueError):
        app_profile.steps_as_code([{"action": "delete_db", "locator": "x"}])


def test_profile_without_element_map_asks_to_explore():
    with pytest.raises(ValueError, match="explore"):
        app_profile.app_map_text({"name": "new-app", "pages": {}})


def test_hidden_sleep_is_rejected():
    code = ("from playwright.sync_api import Page, expect\n\n\ndef test_x(page: Page):\n"
            "    page.wait_for_timeout(3000)\n    expect(page.locator('h1')).to_be_visible()\n")
    check = testgen.check_generated_code(code)
    assert not check.ok and any("wait_for_timeout" in p for p in check.problems)
