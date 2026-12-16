"""Testing our own AI tools: guardrails and plumbing, WITHOUT calling the LLM (no API key needed).
Run: pytest"""
from pathlib import Path

import pytest

from agents import browser_tools
from agents.english_runner import final_status
from agents.healing import Heal, verify_heal
from app.test_generator_app import TestCase, TestSuite, to_excel, to_rows
from mcp_server.test_runner_server import validate_marker, validate_test_id
from pipeline.regression_pipeline import keep_real_tests, summarise_junit


class FakeLocator:
    def __init__(self, count=1, fail=False):
        self._count, self._fail = count, fail
        self.first = self

    def count(self):
        return self._count

    def fill(self, *args, **kwargs):
        if self._fail:
            raise TimeoutError("element not found")


class FakePage:
    """Stands in for a Playwright page so tool logic can be tested without a browser."""
    def __init__(self, locator_count=1, fail=False):
        self.visited = []
        self._locator = FakeLocator(locator_count, fail)

    def goto(self, url):
        self.visited.append(url)

    def locator(self, _):
        return self._locator


# ---- Day 31/35 browser tool guardrails ----

def test_disallowed_site_is_refused_before_navigation():
    page = FakePage()
    result = browser_tools.run_tool(page, "open_page", {"url": "https://www.example.com"})
    assert result.startswith("Refused") and page.visited == []


def test_tool_errors_are_returned_as_text_not_raised():
    result = browser_tools.run_tool(FakePage(fail=True), "fill", {"locator": "#x", "text": "hi"})
    assert result.startswith("Error running fill")


def test_unknown_tool_is_reported():
    assert browser_tools.run_tool(FakePage(), "delete_everything", {}) == "Unknown tool: delete_everything"


# ---- Day 33 verdict rules ----

@pytest.mark.parametrize("verdict, expected", [
    (None, "error"),                                  # agent never called finish_test
    ({"status": "maybe", "reason": "?"}, "error"),     # invalid status
    ({"status": "pass", "reason": "seen"}, "pass"),
    ({"status": "fail", "reason": "not seen"}, "fail"),
])
def test_no_verdict_is_never_a_pass(verdict, expected):
    assert final_status(verdict)[0] == expected


def test_heal_needs_exactly_one_matching_element():
    heal = Heal(locator="#login-button", label="Login", reason="same button")
    assert verify_heal(FakePage(locator_count=1), heal, "Login button")
    assert not verify_heal(FakePage(locator_count=2), heal, "Login button")        # ambiguous
    assert not verify_heal(FakePage(locator_count=1), heal, "Forgot password link")  # label does not match
    assert not verify_heal(FakePage(), Heal(locator="", label="", reason="none"), "Login button")


# ---- Day 32 MCP server input validation ----

def test_marker_allow_list():
    assert validate_marker("smoke") is None
    assert validate_marker("smoke; rm -rf /").startswith("Refused")


def test_test_id_must_be_known_and_well_formed():
    known = ["tests/test_login.py::test_valid_login[chromium]"]
    assert validate_test_id(known[0], known) is None
    assert validate_test_id("tests/test_login.py::test_other", known).startswith("Refused")
    assert validate_test_id("tests/x.py::t; del C:\\", known).startswith("Refused")


# ---- Day 34 pipeline guardrails and parsing ----

def test_planner_cannot_run_invented_tests():
    real = ["tests/a.py::t1", "tests/a.py::t2"]
    tests, reasons = keep_real_tests(["tests/a.py::t1", "tests/admin.py::delete_all"], ["login", "made up"], real)
    assert tests == ["tests/a.py::t1"] and reasons == ["login"]


def test_junit_summary(tmp_path: Path):
    xml = tmp_path / "junit.xml"
    xml.write_text('<testsuites><testsuite><testcase classname="tests.t" name="ok"/>'
                   '<testcase classname="tests.t" name="bad"><failure message="assert 1 == 2"/></testcase>'
                   '</testsuite></testsuites>', encoding="utf-8")
    summary = summarise_junit(xml)
    assert "tests.t::ok passed" in summary and "tests.t::bad FAILURE assert 1 == 2" in summary


# ---- Day 30 generator output formatting ----

def test_generator_export():
    suite = TestSuite(test_cases=[TestCase(id="TC-001", title="Valid login", preconditions="none",
                                           steps=["Open", "Log in"], expected_result="Products page",
                                           priority="High", type="Positive")],
                      questions=["Is there a lockout?"])
    assert to_rows(suite)[0]["Steps"] == "1. Open\n2. Log in"
    assert to_excel(suite)[:2] == b"PK"      # .xlsx files are zip archives
