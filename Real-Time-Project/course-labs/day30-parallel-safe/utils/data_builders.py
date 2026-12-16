"""Test data builders (Day 30): unique, valid data by default; change only what a test is about."""
import uuid


def unique(prefix: str) -> str:
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def new_customer_details() -> dict:
    return {"name": "Parallel Tester", "email": f"qa.{uuid.uuid4().hex[:10]}@shopeasy.test", "password": "Passw0rd!"}


def product(**overrides) -> dict:
    return {"name": unique("Test Lamp"), "category": "Home", "price": 500.0, "stock": 20,
            "description": "Made by a test", "final_sale": False} | overrides
