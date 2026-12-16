"""Test data builders: valid data by default, change only what a test cares about.

    address(pin="060001")            # one invalid field, everything else valid
    card(expiry="01/20")             # an expired card
"""
import uuid
from datetime import date

PASSWORD = "Passw0rd!"
VALID_CARD = "4111 1111 1111 1111"          # passes the Luhn check; documented test card
INVALID_CARD = "4111 1111 1111 1112"        # one digit off: fails the Luhn check


def unique(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def new_user(**overrides) -> dict:
    tag = uuid.uuid4().hex[:8]
    return {"name": "Test Customer", "email": f"qa.{tag}@shopeasy.test", "password": PASSWORD} | overrides


def address(**overrides) -> dict:
    return {"full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road, Indiranagar",
            "city": "Bengaluru", "state": "Karnataka", "pin": "560001"} | overrides


def future_expiry(years: int = 3) -> str:
    today = date.today()
    return f"{today.month:02d}/{(today.year + years) % 100:02d}"


def upi(upi_id: str = "asha@okbank") -> dict:
    return {"payment_method": "upi", "upi_id": upi_id}


def card(number: str = VALID_CARD, expiry: str | None = None, cvv: str = "123") -> dict:
    return {"payment_method": "card", "card_number": number, "card_expiry": expiry or future_expiry(), "card_cvv": cvv}


def netbanking(bank: str = "HDFC Bank") -> dict:
    return {"payment_method": "netbanking", "bank": bank}


def cod() -> dict:
    return {"payment_method": "cod"}


def product(**overrides) -> dict:
    return {"name": unique("Test Product"), "category": "Home", "price": 500.0, "stock": 20,
            "description": "Created by an automated test.", "final_sale": False} | overrides
