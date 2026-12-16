"""Module 3: a realistic load test for ShopEasy with Locust.

Run against a ShopEasy YOU started (never against a site you do not own):

    locust -f locustfile.py --host http://127.0.0.1:8000                       # web UI on http://localhost:8089
    locust -f locustfile.py --host http://127.0.0.1:8000 --headless -u 20 -r 5 -t 60s --csv results/run --html results/report.html

The run FAILS (exit code 1) when it misses the targets in THRESHOLDS: that is how a CI job gates a release.
"""
import random
import uuid

import requests
from locust import HttpUser, between, events, task

PRODUCT_IDS = list(range(1, 13))
SEARCHES = ["mouse", "book", "lamp", "shirt", "keyboard", "bottle"]
ADDRESS = {"full_name": "Load Tester", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
           "state": "Karnataka", "pin": "560001", "payment_method": "upi", "upi_id": "load@okbank"}

LOAD_PRODUCT = {"id": None}          # created once before the run (see prepare_test_data)

# Targets agreed with the team (an SLA). Times in milliseconds.
THRESHOLDS = {"max_fail_ratio": 0.01, "p95_ms": 800, "checkout_p95_ms": 1500}


@events.test_start.add_listener
def prepare_test_data(environment, **kwargs):
    """Test data for the run: one product with a huge stock, so thousands of orders never run out.
    Real load tests prepare data the same way (an admin API, a seed script), never with the shop's real stock."""
    admin = requests.post(f"{environment.host}/api/auth/login", timeout=10,
                          json={"email": "admin@shopeasy.test", "password": "Admin@123"}).json()["token"]
    product = requests.post(f"{environment.host}/api/products", timeout=10,
                            headers={"Authorization": f"Bearer {admin}"},
                            json={"name": f"Load Test Item {uuid.uuid4().hex[:6]}", "category": "Home", "price": 199.0,
                                  "stock": 1_000_000, "description": "Made for load tests.", "final_sale": False})
    LOAD_PRODUCT["id"] = product.json()["id"]


class Shopper(HttpUser):
    """One virtual user = one shopper. Tasks are picked at random by weight:
    most shoppers browse, some search, fewer add to cart, and only a few buy (like a real shop)."""
    wait_time = between(1, 3)            # think time: real people pause between clicks

    def on_start(self):
        """Each virtual user registers its own account, so carts never collide."""
        email = f"load.{uuid.uuid4().hex[:10]}@shopeasy.test"
        self.client.post("/api/auth/register", json={"name": "Load Tester", "email": email, "password": "Passw0rd!"},
                         name="/api/auth/register")
        token = self.client.post("/api/auth/login", json={"email": email, "password": "Passw0rd!"},
                                 name="/api/auth/login").json()["token"]
        self.client.headers["Authorization"] = f"Bearer {token}"
        self.in_cart = 0                 # ShopEasy allows at most 10 of one product in a cart

    @task(6)
    def browse(self):
        self.client.get("/api/products", params={"page": random.choice([1, 2])}, name="/api/products")

    @task(3)
    def search(self):
        self.client.get("/api/products", params={"q": random.choice(SEARCHES)}, name="/api/products?q=[text]")

    @task(3)
    def view_product(self):
        # name= groups /api/products/1, /api/products/2 ... into ONE line of the report
        self.client.get(f"/api/products/{random.choice(PRODUCT_IDS)}", name="/api/products/[id]")

    @task(2)
    def add_to_cart(self):
        if self.in_cart >= 9:
            return self.checkout()
        self.client.post("/api/cart/items", json={"product_id": LOAD_PRODUCT["id"], "quantity": 1},
                         name="/api/cart/items")
        self.in_cart += 1
        self.client.get("/api/cart", name="/api/cart")

    @task(1)
    def checkout(self):
        """A business check, not only a status check: catch_response lets us fail a 201 that is wrong."""
        if self.in_cart == 0:
            self.client.post("/api/cart/items", json={"product_id": LOAD_PRODUCT["id"], "quantity": 1},
                             name="/api/cart/items")
        with self.client.post("/api/orders", json=ADDRESS, name="/api/orders", catch_response=True) as response:
            if response.status_code != 201:
                response.failure(f"order refused: {response.status_code} {response.text[:120]}")
            elif not response.json().get("number", "").startswith("SE-"):
                response.failure("order has no SE- number")
            else:
                response.success()
        self.in_cart = 0


@events.quitting.add_listener
def check_thresholds(environment, **kwargs):
    """Runs when the test ends: turn the SLA into a pass/fail exit code."""
    stats = environment.stats
    problems = []
    if stats.total.fail_ratio > THRESHOLDS["max_fail_ratio"]:
        problems.append(f"fail ratio {stats.total.fail_ratio:.2%} > {THRESHOLDS['max_fail_ratio']:.0%}")
    p95 = stats.total.get_response_time_percentile(0.95)
    if p95 > THRESHOLDS["p95_ms"]:
        problems.append(f"overall p95 {p95:.0f} ms > {THRESHOLDS['p95_ms']} ms")
    orders = stats.get("/api/orders", "POST")
    if orders.num_requests and orders.get_response_time_percentile(0.95) > THRESHOLDS["checkout_p95_ms"]:
        problems.append(f"checkout p95 {orders.get_response_time_percentile(0.95):.0f} ms > {THRESHOLDS['checkout_p95_ms']} ms")
    if problems:
        print("THRESHOLDS MISSED: " + "; ".join(problems))
        environment.process_exit_code = 1
    else:
        print(f"THRESHOLDS MET: fail ratio {stats.total.fail_ratio:.2%}, p95 {p95:.0f} ms")
        environment.process_exit_code = 0
