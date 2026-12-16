"""Developer tests: run the app in memory with FastAPI's TestClient and a fresh database per test."""
import os
import tempfile
from pathlib import Path

os.environ["SHOPEASY_DB"] = str(Path(tempfile.mkdtemp()) / "test.db")
os.environ["SHOPEASY_LATENCY_MS"] = "0"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from shopeasy_app import db, settings  # noqa: E402
from shopeasy_app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_data():
    settings.BUGS = False
    db.reset()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def login(client, email="asha@shopeasy.test", password="Passw0rd!"):
    token = client.post("/api/auth/login", json={"email": email, "password": password}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def asha(client):
    return login(client)


@pytest.fixture
def admin(client):
    return login(client, "admin@shopeasy.test", "Admin@123")


ADDRESS = {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
           "state": "Karnataka", "pin": "560001", "payment_method": "upi", "upi_id": "asha@okbank"}
