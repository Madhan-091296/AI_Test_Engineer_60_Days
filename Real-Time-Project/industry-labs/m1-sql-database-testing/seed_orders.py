"""Give ShopEasy some order history to practise SQL on, by placing orders THROUGH THE API
(the way real data is made), never by inserting rows by hand.

    python seed_orders.py                       # ShopEasy at http://127.0.0.1:8000
    python seed_orders.py --url http://127.0.0.1:8123
"""
import argparse
import json
import urllib.request

ADDRESS = {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
           "state": "Karnataka", "pin": "560001"}

# who, [(product_id, quantity)], coupon, delivery, payment, then: None | "cancel" | "deliver"
ORDERS = [
    ("asha@shopeasy.test", [(1, 2), (5, 1)], "FIRST10", "standard", {"payment_method": "upi", "upi_id": "asha@okbank"}, "deliver"),
    ("asha@shopeasy.test", [(3, 1)], None, "express", {"payment_method": "netbanking", "bank": "HDFC Bank"}, None),
    ("ravi@shopeasy.test", [(9, 4), (8, 2)], None, "standard", {"payment_method": "cod"}, None),
    ("ravi@shopeasy.test", [(2, 1)], None, "express", {"payment_method": "upi", "upi_id": "ravi@okbank"}, "cancel"),
    ("meera@shopeasy.test", [(11, 3), (12, 1), (6, 1)], "FIRST10", "standard", {"payment_method": "upi", "upi_id": "meera@okbank"}, "deliver"),
    ("meera@shopeasy.test", [(7, 1)], None, "standard", {"payment_method": "cod"}, None),
]


def call(url, method, path, body=None, token=None):
    request = urllib.request.Request(url + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(request, timeout=15) as response:
        text = response.read()
        return json.loads(text) if text else None


def seed(url: str, quiet: bool = False) -> list[str]:
    numbers = []
    for email, items, coupon, delivery, payment, then in ORDERS:
        token = call(url, "POST", "/api/auth/login", {"email": email, "password": "Passw0rd!"})["token"]
        for product_id, quantity in items:
            call(url, "POST", "/api/cart/items", {"product_id": product_id, "quantity": quantity}, token)
        if coupon:
            call(url, "POST", "/api/cart/coupon", {"code": coupon}, token)
        call(url, "PUT", "/api/cart/delivery", {"delivery": delivery}, token)
        order = call(url, "POST", "/api/orders", ADDRESS | payment, token)
        if then == "cancel":
            call(url, "POST", f"/api/orders/{order['number']}/cancel", token=token)
        elif then == "deliver":
            call(url, "POST", f"/api/test/orders/{order['number']}/delivered?days_ago=3")
        numbers.append(order["number"])
        if not quiet:
            print(f"{order['number']}  {email:22}  Rs {order['total']:>9,.2f}  {then or 'placed'}")
    return numbers


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    seed(parser.parse_args().url)


if __name__ == "__main__":
    main()
