"""Read config/config.json once; environment variables override it (BASE_URL, PASSWORD)."""
import json
import os
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@cache
def get_config() -> dict:
    with open(ROOT / "config" / "config.json", encoding="utf-8") as f:
        config = json.load(f)
    config["base_url"] = os.getenv("BASE_URL", config["base_url"])
    # the demo password is public; real projects keep passwords only in environment variables or a vault
    config["password"] = os.getenv("PASSWORD", "secret_sauce")
    return config
