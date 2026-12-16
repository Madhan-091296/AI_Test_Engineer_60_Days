"""All settings in one place. Values come from config/environments.json, then .env, then real environment
variables (highest priority), so CI can change anything without code changes."""
import json
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    env: str
    base_url: str | None
    start_app: bool
    app_dir: Path
    admin_email: str
    admin_password: str
    expect_timeout_ms: int = 7_000


def load() -> Settings:
    env = os.getenv("TEST_ENV", "local")
    envs = json.loads((ROOT / "config" / "environments.json").read_text(encoding="utf-8"))
    if env not in envs:
        raise ValueError(f"Unknown TEST_ENV {env!r}; choose one of {sorted(envs)}")
    chosen = envs[env]
    base_url = os.getenv("BASE_URL") or chosen["base_url"]
    return Settings(
        env=env,
        base_url=base_url,
        start_app=chosen["start_app"] and not os.getenv("BASE_URL"),
        app_dir=Path(os.getenv("SHOPEASY_APP_DIR", ROOT.parent / "shopeasy-app")),
        admin_email=os.getenv("ADMIN_EMAIL", "admin@shopeasy.test"),
        admin_password=os.getenv("ADMIN_PASSWORD", "Admin@123"),   # demo value; real secrets only from env
    )


SETTINGS = load()
