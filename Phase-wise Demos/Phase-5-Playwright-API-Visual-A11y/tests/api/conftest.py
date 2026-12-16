"""API fixtures (Day 27): one request context, a client, a token, and a fresh booking per test with cleanup.
No browser is started for API tests: APIRequestContext sends HTTP requests directly."""
import os

import pytest

from api.booking_client import BookingClient


@pytest.fixture(scope="session")
def api_request(playwright):
    context = playwright.request.new_context(
        base_url=os.getenv("BOOKER_URL", "https://restful-booker.herokuapp.com"),
        extra_http_headers={"Accept": "application/json"},
        timeout=15_000,                     # never call an API without a timeout
    )
    yield context
    context.dispose()                       # close connections at the end of the run


@pytest.fixture(scope="session")
def client(api_request):
    return BookingClient(api_request)


@pytest.fixture(scope="session")
def token(client):
    # demo credentials published in the API docs; real projects read them from environment variables
    response = client.auth(os.getenv("BOOKER_USER", "admin"), os.getenv("BOOKER_PASS", "password123"))
    return response.json()["token"]


@pytest.fixture
def booking_data():
    return {
        "firstname": "Asha", "lastname": "Rao", "totalprice": 1500, "depositpaid": True,
        "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-12"},
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def booking_id(client, token, booking_data):
    """Create a booking for this test only, and delete it afterwards: tests stay independent."""
    new_id = client.create(booking_data).json()["bookingid"]
    yield new_id
    client.delete(new_id, token)
