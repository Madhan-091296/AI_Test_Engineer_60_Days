"""The web UI loads and its free (no-AI) features work. Uses Streamlit's headless AppTest."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = pytest.mark.offline
APP = str(Path(__file__).resolve().parents[2] / "app" / "streamlit_app.py")


def test_app_loads_without_errors():
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert not at.exception
    assert [t.label for t in at.tabs][:2] == ["Ask the docs", "Requirement → test cases"]


def test_free_search_button_shows_chunks():
    at = AppTest.from_file(APP, default_timeout=120).run()
    next(b for b in at.button if b.label == "Search only (free)").click().run()
    assert not at.exception and len(at.dataframe) >= 1
