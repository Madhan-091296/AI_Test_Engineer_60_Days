"""Day 31: one place for settings. environments.json says WHERE to test (TEST_ENV picks one);
secrets come only from environment variables or a local .env file that is never committed."""
import json
import os
from functools import cache
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")                      # does nothing if there is no .env file


def required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Set the environment variable {name} (or put it in .env; see .env.example)")
    return value


@cache
def get_config() -> dict:
    env = os.getenv("TEST_ENV", "local")
    environments = json.loads((ROOT / "config" / "environments.json").read_text(encoding="utf-8"))
    if env not in environments:
        raise ValueError(f"Unknown TEST_ENV {env!r}; choose one of {sorted(environments)}")
    config = dict(environments[env], env=env)
    config["base_url"] = os.getenv("BASE_URL", config["base_url"])
    config["admin"] = {"email": os.getenv("ADMIN_EMAIL", "admin@shopeasy.test"), "password": required("ADMIN_PASSWORD")}
    return config
