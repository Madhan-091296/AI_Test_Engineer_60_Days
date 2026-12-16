"""REQ-AUTH: registration, login, lockout and sessions, through the API."""
import pytest
from jsonschema import validate

from framework.api.client import ok
from framework.data import builders
from framework.schemas.contracts import ERROR

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_register_then_login_returns_a_token(api):
    user = builders.new_user()
    created = api.auth.register(**user)
    assert created.status == 201
    assert created.json()["email"] == user["email"] and created.json()["role"] == "customer"
    login = api.auth.login(user["email"], user["password"])
    assert login.status == 200 and len(login.json()["token"]) > 20


def test_me_returns_the_logged_in_user(customer):
    me = ok(customer.api.auth.me())
    assert me["email"] == customer.email and me["role"] == "customer"


def test_wrong_password_is_rejected(api, customer):
    response = api.auth.login(customer.email, "Wrong-pass1!")
    assert response.status == 401
    validate(response.json(), ERROR)
    assert response.json()["error"]["code"] == "invalid_credentials"


def test_locked_account_cannot_log_in(api):
    response = api.auth.login("locked@shopeasy.test", builders.PASSWORD)
    assert response.status == 423
    assert response.json()["error"]["message"] == "Your account is locked. Contact support."


def test_five_wrong_passwords_lock_the_account(api, customer):
    for _ in range(5):
        assert api.auth.login(customer.email, "Wrong-pass1!").status == 401
    assert api.auth.login(customer.email, customer.password).status == 423


def test_email_must_be_unique(api, customer):
    response = api.auth.register("Another Name", customer.email, builders.PASSWORD)
    assert response.status == 409 and response.json()["error"]["field"] == "email"


@pytest.mark.parametrize("password", ["Sh0rt!", "nodigits!!", "NoSymbol123"], ids=["too_short", "no_digit", "no_symbol"])
def test_weak_passwords_are_rejected(api, password):
    response = api.auth.register("Weak Pass", builders.new_user()["email"], password)
    assert response.status == 422 and response.json()["error"]["code"] == "weak_password"


@pytest.mark.security
def test_protected_endpoint_needs_a_token(api):
    response = api.cart.get()
    assert response.status == 401 and response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.security
def test_logout_ends_the_session(customer):
    assert customer.api.auth.logout().status == 204
    assert customer.api.auth.me().status == 401
