from dataclasses import dataclass

from framework.api.client import ShopEasyApi


@dataclass
class Customer:
    """A customer created for one test: their details, their API token, and the API as them."""
    name: str
    email: str
    password: str
    token: str
    api: ShopEasyApi
