"""The explorer on a real, different application (TodoMVC): any web app can be profiled. No AI involved."""
import json
import shutil

import pytest

from copilot import config, explore

pytestmark = pytest.mark.offline


def test_explore_a_second_application(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_PROFILES_DIR", tmp_path)                    # do not touch the real profiles
    shutil.copy(config.ROOT / "data" / "app_profiles" / "todomvc.json", tmp_path / "todomvc.json")
    profile = explore.explore("todomvc")
    locators = {e["locator"] for e in profile["pages"]["/#/"]}
    assert 'input[placeholder="What needs to be done?"]' in locators
    assert '[data-testid="todo-item"]' in locators                                  # revealed by setup_steps
    assert json.loads((tmp_path / "todomvc.json").read_text(encoding="utf-8"))["pages"]


def test_explorer_refuses_hosts_outside_the_profile(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_PROFILES_DIR", tmp_path)
    bad = {"name": "bad", "base_url": "https://example.com", "allowed_hosts": ["www.saucedemo.com"],
           "login_steps": [], "explore_paths": [], "pages": {}}
    (tmp_path / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
    with pytest.raises(ValueError, match="outside"):
        explore.explore("bad")
