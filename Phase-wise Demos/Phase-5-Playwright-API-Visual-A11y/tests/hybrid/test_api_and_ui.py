"""Day 27: API and UI together. The demo page shows a list of fruits it gets from /api/v1/fruits.
Check that the UI shows exactly what the API returns, check the API call the UI makes, and check
how the UI behaves when the API fails."""
import pytest
from jsonschema import validate
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.hybrid
PAGE_URL = "https://demo.playwright.dev/api-mocking"
API_URL = PAGE_URL + "/api/v1/fruits"
FRUITS_SCHEMA = {
    "type": "array", "minItems": 1,
    "items": {"type": "object", "required": ["name", "id"],
              "properties": {"name": {"type": "string"}, "id": {"type": "integer"}}},
}


def fruit_items(page: Page):
    return page.get_by_role("list").first.get_by_role("listitem")


def test_ui_shows_what_the_api_returns(page: Page):
    api_names = [f["name"] for f in page.request.get(API_URL).json()]   # page.request shares cookies with the page
    page.goto(PAGE_URL)
    expect(fruit_items(page)).to_have_text(api_names)                    # same items, same order


def test_api_call_made_by_the_ui_matches_the_contract(page: Page):
    with page.expect_response("**/api/v1/fruits") as response_info:
        page.goto(PAGE_URL)
    response = response_info.value
    assert response.status == 200
    assert response.request.method == "GET"
    validate(instance=response.json(), schema=FRUITS_SCHEMA)


@pytest.mark.finding
def test_finding_fruits_api_sends_wrong_content_type(page: Page):
    response = page.request.get(API_URL)
    assert response.headers["content-type"] == "application/octet-stream"   # should be application/json


def test_ui_when_the_api_fails(page: Page):
    """A real tester question: what does the user see when the server fails? Here: an empty list and
    no error message. Decide with the team whether that is acceptable, and keep the test as a record."""
    page.route("**/api/v1/fruits", lambda route: route.fulfill(status=500, body="Internal Server Error"))
    page.goto(PAGE_URL)
    expect(page.get_by_role("heading", name="Render a List of Fruits")).to_be_visible()
    expect(fruit_items(page)).to_have_count(0)
