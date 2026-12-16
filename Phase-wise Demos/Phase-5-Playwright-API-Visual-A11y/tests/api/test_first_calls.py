"""Day 26: first API calls with Playwright, on JSONPlaceholder (a free fake API).
Read a request and a response: method, URL, query parameters, headers, JSON body, status code."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.api


@pytest.fixture(scope="module")
def jsonplaceholder(playwright):
    context = playwright.request.new_context(base_url="https://jsonplaceholder.typicode.com", timeout=15_000)
    yield context
    context.dispose()


def test_get_one_post(jsonplaceholder):
    response = jsonplaceholder.get("/posts/1")
    assert response.status == 200
    assert response.headers["content-type"].startswith("application/json")
    post = response.json()
    assert post["id"] == 1 and post["userId"] == 1 and post["title"]


def test_query_parameters_filter_results(jsonplaceholder):
    posts = jsonplaceholder.get("/posts", params={"userId": 2}).json()     # /posts?userId=2
    assert len(posts) == 10
    assert {p["userId"] for p in posts} == {2}


def test_create_returns_201_and_echoes_body(jsonplaceholder):
    new_post = {"title": "Login bug", "body": "Error text is wrong", "userId": 7}
    response = jsonplaceholder.post("/posts", data=new_post)               # dict -> JSON body
    assert response.status == 201
    assert response.json() == {**new_post, "id": 101}                      # fake API: nothing is saved


def test_unknown_resource_returns_404(jsonplaceholder):
    response = jsonplaceholder.get("/posts/99999")
    assert response.status == 404
    assert not response.ok                                                 # ok is True only for 2xx
    expect(response).not_to_be_ok()


def test_delete_returns_200(jsonplaceholder):
    assert jsonplaceholder.delete("/posts/1").status == 200
