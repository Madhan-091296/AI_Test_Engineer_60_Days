"""Read config/config.json once; environment variables win (BASE_URL, CUSTOMER_PASSWORD, ADMIN_PASSWORD)."""
import json
import os
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@cache
def get_config() -> dict:
    config = json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))
    config["base_url"] = os.getenv("BASE_URL", config["base_url"])
    # practice passwords; in a real project they come only from environment variables or a vault
    config["customer"]["password"] = os.getenv("CUSTOMER_PASSWORD", "Passw0rd!")
    config["admin"]["password"] = os.getenv("ADMIN_PASSWORD", "Admin@123")
    return config
