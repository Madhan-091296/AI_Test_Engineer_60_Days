"""Restful Booker API tests (Days 26-27): status codes, body, schema, auth, CRUD, negatives, timing."""
import time

import pytest
from jsonschema import validate
from playwright.sync_api import expect

from schemas.booking_schema import BOOKING, CREATED

pytestmark = pytest.mark.api


def test_health_check(client):
    assert client.ping().status == 201              # this API uses 201 for /ping (documented quirk)


def test_auth_returns_token(client):
    response = client.auth("admin", "password123")
    expect(response).to_be_ok()                     # any 2xx; shows the response body if it fails
    assert len(response.json()["token"]) > 5


def test_create_booking(client, token, booking_data):
    response = client.create(booking_data)
    assert response.status == 200
    body = response.json()
    validate(instance=body, schema=CREATED)
    assert body["booking"] == booking_data
    client.delete(body["bookingid"], token)         # clean up


def test_get_booking(client, booking_id, booking_data):
    response = client.get(booking_id)
    assert response.status == 200
    assert response.headers["content-type"].startswith("application/json")
    validate(instance=response.json(), schema=BOOKING)
    assert response.json() == booking_data


def test_update_booking_with_token(client, token, booking_id, booking_data):
    changed = {**booking_data, "totalprice": 1800}
    assert client.update(booking_id, changed, token).status == 200
    assert client.get(booking_id).json()["totalprice"] == 1800


def test_update_without_token_is_forbidden(client, booking_id, booking_data):
    assert client.update(booking_id, booking_data).status == 403


def test_patch_changes_only_one_field(client, token, booking_id, booking_data):
    assert client.patch(booking_id, {"additionalneeds": "Dinner"}, token).status == 200
    after = client.get(booking_id).json()
    assert after["additionalneeds"] == "Dinner"
    assert {k: v for k, v in after.items() if k != "additionalneeds"} == \
           {k: v for k, v in booking_data.items() if k != "additionalneeds"}


def test_delete_then_get_returns_404(client, token, booking_data):
    new_id = client.create(booking_data).json()["bookingid"]
    assert client.delete(new_id, token).status == 201        # another quirk: 201 for delete
    assert client.get(new_id).status == 404


def test_get_unknown_id_returns_404(client):
    response = client.get(999999999)
    assert response.status == 404 and not response.ok


def test_search_by_name_finds_new_booking(client, booking_id):
    ids = [b["bookingid"] for b in client.search(firstname="Asha", lastname="Rao").json()]
    assert booking_id in ids


@pytest.mark.parametrize("name, price", [("Ravi", 900), ("Meera", 2500), ("José", 1200)])
def test_create_many_bookings(client, token, booking_data, name, price):
    data = {**booking_data, "firstname": name, "totalprice": price}
    body = client.create(data).json()
    assert body["booking"]["firstname"] == name and body["booking"]["totalprice"] == price
    client.delete(body["bookingid"], token)


def test_response_time_under_3_seconds(client, booking_id):
    start = time.perf_counter()
    client.get(booking_id)
    assert time.perf_counter() - start < 3


# ---- Findings: behaviour that looks wrong. They PASS while the bug exists, so the suite records
# ---- reality; when the API is fixed they fail and tell you to update the expectation.

@pytest.mark.finding
def test_finding_bad_credentials_return_200(client):
    response = client.auth("admin", "wrong")
    assert response.status == 200                       # should be 401
    assert response.json() == {"reason": "Bad credentials"}


@pytest.mark.finding
def test_finding_missing_field_returns_500(client, booking_data):
    data = {k: v for k, v in booking_data.items() if k != "firstname"}
    assert client.create(data).status == 500            # should be 400 with a message
