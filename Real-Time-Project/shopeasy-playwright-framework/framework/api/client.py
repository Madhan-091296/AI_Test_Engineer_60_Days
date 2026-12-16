"""ShopEasy API client built on Playwright's APIRequestContext.

    api = ShopEasyApi(request_context)              # anonymous
    customer = api.with_token(token)                # the same API as a logged-in user
    customer.cart.add(product_id=1, quantity=2)

Methods return Playwright APIResponse objects, so tests can check status codes and bodies themselves.
Use `ok(response)` in fixtures and setup steps: it fails loudly, with the body, when a call does not succeed.
"""
from playwright.sync_api import APIRequestContext, APIResponse


def ok(response: APIResponse):
    """Return the JSON body of a successful response, or fail with everything needed to debug it."""
    if not response.ok:
        raise AssertionError(f"{response.url} returned {response.status}: {response.text()}")
    return response.json() if response.text() else None


class _Resource:
    def __init__(self, api: "ShopEasyApi"):
        self.api = api

    def _call(self, method: str, path: str, **kwargs) -> APIResponse:
        return self.api.call(method, path, **kwargs)


class AuthApi(_Resource):
    def register(self, name: str, email: str, password: str) -> APIResponse:
        return self._call("post", "/api/auth/register", data={"name": name, "email": email, "password": password})

    def login(self, email: str, password: str) -> APIResponse:
        return self._call("post", "/api/auth/login", data={"email": email, "password": password})

    def logout(self) -> APIResponse:
        return self._call("post", "/api/auth/logout")

    def me(self) -> APIResponse:
        return self._call("get", "/api/me")


class ProductsApi(_Resource):
    def list(self, **params) -> APIResponse:
        return self._call("get", "/api/products", params=params)

    def get(self, product_id: int) -> APIResponse:
        return self._call("get", f"/api/products/{product_id}")

    def create(self, product: dict) -> APIResponse:
        return self._call("post", "/api/products", data=product)

    def replace(self, product_id: int, product: dict) -> APIResponse:
        return self._call("put", f"/api/products/{product_id}", data=product)

    def patch(self, product_id: int, fields: dict) -> APIResponse:
        return self._call("patch", f"/api/products/{product_id}", data=fields)

    def delete(self, product_id: int) -> APIResponse:
        return self._call("delete", f"/api/products/{product_id}")

    def review(self, product_id: int, rating, comment: str) -> APIResponse:
        return self._call("post", f"/api/products/{product_id}/reviews", data={"rating": rating, "comment": comment})


class CartApi(_Resource):
    def get(self) -> APIResponse:
        return self._call("get", "/api/cart")

    def add(self, product_id, quantity=1) -> APIResponse:
        return self._call("post", "/api/cart/items", data={"product_id": product_id, "quantity": quantity})

    def set_quantity(self, product_id: int, quantity) -> APIResponse:
        return self._call("patch", f"/api/cart/items/{product_id}", data={"quantity": quantity})

    def remove(self, product_id: int) -> APIResponse:
        return self._call("delete", f"/api/cart/items/{product_id}")

    def apply_coupon(self, code: str) -> APIResponse:
        return self._call("post", "/api/cart/coupon", data={"code": code})

    def remove_coupon(self) -> APIResponse:
        return self._call("delete", "/api/cart/coupon")

    def set_delivery(self, delivery: str) -> APIResponse:
        return self._call("put", "/api/cart/delivery", data={"delivery": delivery})


class OrdersApi(_Resource):
    def place(self, details: dict) -> APIResponse:
        return self._call("post", "/api/orders", data=details)

    def list(self) -> APIResponse:
        return self._call("get", "/api/orders")

    def get(self, number: str) -> APIResponse:
        return self._call("get", f"/api/orders/{number}")

    def cancel(self, number: str) -> APIResponse:
        return self._call("post", f"/api/orders/{number}/cancel")

    def request_return(self, number: str) -> APIResponse:
        return self._call("post", f"/api/orders/{number}/return")

    def set_status(self, number: str, status: str) -> APIResponse:
        return self._call("patch", f"/api/orders/{number}/status", data={"status": status})


class TestSupportApi(_Resource):
    __test__ = False                     # not a Pytest test class, despite the name

    def reset(self) -> APIResponse:
        return self._call("post", "/api/test/reset")

    def mark_delivered(self, number: str, days_ago: int = 0) -> APIResponse:
        return self._call("post", f"/api/test/orders/{number}/delivered", params={"days_ago": days_ago})


class ShopEasyApi:
    def __init__(self, request: APIRequestContext, token: str | None = None):
        self.request, self.token = request, token
        self.auth, self.products, self.cart = AuthApi(self), ProductsApi(self), CartApi(self)
        self.orders, self.test_support = OrdersApi(self), TestSupportApi(self)

    def with_token(self, token: str) -> "ShopEasyApi":
        return ShopEasyApi(self.request, token)

    def call(self, method: str, path: str, **kwargs) -> APIResponse:
        headers = kwargs.pop("headers", {})
        if self.token:
            headers = {"Authorization": f"Bearer {self.token}", **headers}
        return getattr(self.request, method)(path, headers=headers, **kwargs)
