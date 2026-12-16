"""Day 24: control the network. Block, mock, modify, wait for, and record/replay (HAR) responses."""
import base64
import json

import pytest
from playwright.sync_api import Browser, Page, expect

from pages.pages import LoginPage

pytestmark = pytest.mark.network
FRUITS_PAGE = "https://demo.playwright.dev/api-mocking"
FRUITS_API = "*/**/api/v1/fruits"


def test_block_images_still_lets_user_shop(page: Page):
    page.route("**/*.{png,jpg,jpeg,svg}", lambda route: route.abort())
    LoginPage(page).open().login("standard_user", "secret_sauce")
    expect(page.locator(".inventory_item")).to_have_count(6)


def test_mocked_api_response(page: Page):
    page.route(FRUITS_API, lambda route: route.fulfill(json=[{"name": "Strawberry", "id": 21}]))
    page.goto(FRUITS_PAGE)
    expect(page.get_by_text("Strawberry")).to_be_visible()


def test_modify_real_response(page: Page):
    """Let the real request happen, then change its answer: add one fruit to the real list."""
    def add_fruit(route):
        response = route.fetch()                       # the real response from the server
        fruits = response.json()
        fruits.append({"name": "Loquat", "id": 100})
        route.fulfill(response=response, json=fruits)

    page.route(FRUITS_API, add_fruit)
    page.goto(FRUITS_PAGE)
    expect(page.get_by_text("Loquat", exact=True)).to_be_visible()
    expect(page.get_by_text("Strawberry")).to_be_visible()     # real data is still there


def test_wait_for_real_response(page: Page):
    with page.expect_response("**/api/v1/fruits") as response_info:
        page.goto(FRUITS_PAGE)
    assert response_info.value.status == 200


def test_record_and_replay_with_har(browser: Browser, tmp_path):
    har = tmp_path / "fruits.har"
    # 1. Record: real network, responses saved to the HAR file when the context closes
    context = browser.new_context()
    page = context.new_page()
    page.route_from_har(har, url=FRUITS_API, update=True, update_content="embed")
    page.goto(FRUITS_PAGE)
    expect(page.get_by_text("Strawberry")).to_be_visible()
    context.close()

    # 2. Edit the recording (a quick way to create test data), to prove the replay uses the file
    data = json.loads(har.read_text(encoding="utf-8"))
    content = data["log"]["entries"][0]["response"]["content"]
    fruits = json.loads(base64.b64decode(content["text"]))
    fruits.append({"name": "Recorded Mango", "id": 999})
    content["text"] = base64.b64encode(json.dumps(fruits).encode()).decode()
    content.pop("size", None)
    har.write_text(json.dumps(data), encoding="utf-8")

    # 3. Replay: matching requests are answered from the file, never from the server
    context = browser.new_context()
    page = context.new_page()
    page.route_from_har(har, url=FRUITS_API, not_found="abort")
    page.goto(FRUITS_PAGE)
    expect(page.get_by_text("Recorded Mango")).to_be_visible()
    context.close()
