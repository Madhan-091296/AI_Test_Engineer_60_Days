"""Settings for AI-generated Playwright tests (they use pytest-playwright's `page` fixture)."""
import pytest


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1366, "height": 900}}
