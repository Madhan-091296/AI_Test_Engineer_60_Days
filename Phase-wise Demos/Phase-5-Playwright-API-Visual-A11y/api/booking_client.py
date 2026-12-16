"""API client for Restful Booker (Day 27), built on Playwright's APIRequestContext.

One place for paths, auth and JSON. The base URL, default headers and timeout are set once when the
context is created (see tests/api/conftest.py), so every call here is short.
"""
from playwright.sync_api import APIRequestContext, APIResponse


class BookingClient:
    def __init__(self, request: APIRequestContext):
        self.request = request

    @staticmethod
    def _auth(token: str | None) -> dict:
        return {"Cookie": f"token={token}"} if token else {}       # this API reads the token from a cookie

    def ping(self) -> APIResponse:
        return self.request.get("/ping")

    def auth(self, username: str, password: str) -> APIResponse:
        return self.request.post("/auth", data={"username": username, "password": password})

    def create(self, booking: dict) -> APIResponse:
        return self.request.post("/booking", data=booking)          # a dict is sent as JSON

    def get(self, booking_id: int) -> APIResponse:
        return self.request.get(f"/booking/{booking_id}")

    def search(self, **params) -> APIResponse:
        return self.request.get("/booking", params=params)          # ?firstname=Asha&lastname=Rao

    def update(self, booking_id: int, booking: dict, token: str | None = None) -> APIResponse:
        return self.request.put(f"/booking/{booking_id}", data=booking, headers=self._auth(token))

    def patch(self, booking_id: int, fields: dict, token: str) -> APIResponse:
        return self.request.patch(f"/booking/{booking_id}", data=fields, headers=self._auth(token))

    def delete(self, booking_id: int, token: str) -> APIResponse:
        return self.request.delete(f"/booking/{booking_id}", headers=self._auth(token))
