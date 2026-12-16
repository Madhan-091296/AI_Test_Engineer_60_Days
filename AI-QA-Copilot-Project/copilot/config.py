"""Settings in one place (Module 1). Environment variables override the defaults; secrets never live here."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("COPILOT_DATA_DIR", ROOT / ".data"))
KNOWLEDGE_DIR = ROOT / "knowledge"
PROMPTS_DIR = ROOT / "copilot" / "prompts"
GENERATED_TESTS_DIR = ROOT / "generated_tests"
TRACE_FILE = DATA_DIR / "traces.jsonl"

# Where the model runs: "anthropic" (Claude API) or "bedrock" (Amazon Bedrock, same Messages API via the SDK)
PROVIDER = os.getenv("COPILOT_PROVIDER", "anthropic")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

MODEL = os.getenv("COPILOT_MODEL", "claude-opus-5-5")              # reasoning, agents, generation
SMALL_MODEL = os.getenv("COPILOT_SMALL_MODEL", "claude-haiku-5-5")  # judges, summaries, cheap checks

# USD per million tokens (input, output). Check the provider's pricing page; prices change.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}

# The application under test is described by a profile in data/app_profiles/<COPILOT_APP>.json
# (base URL, allowed hosts, login steps, pages to explore). Switch apps with one setting.
APP = os.getenv("COPILOT_APP", "saucedemo")
APP_PROFILES_DIR = ROOT / "data" / "app_profiles"


def _allowed_hosts() -> set[str]:
    import json
    profile = APP_PROFILES_DIR / f"{APP}.json"
    if profile.exists():
        return set(json.loads(profile.read_text(encoding="utf-8"))["allowed_hosts"])
    return {"www.saucedemo.com"}


ALLOWED_HOSTS = _allowed_hosts()        # where agents and generated tests may go
MAX_INPUT_CHARS = 20_000                # input guardrail: bounded cost
RETRIEVAL_K = 4


def provider_model_id(model: str) -> str:
    """Bedrock model ids take an 'anthropic.' prefix; the Claude API uses the plain id."""
    if PROVIDER == "bedrock" and not model.startswith("anthropic."):
        return f"anthropic.{model}"
    return model


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Approximate: uses first-party prices. Bedrock pricing is set by AWS; check its pricing page."""
    price_in, price_out = PRICES.get(model.removeprefix("anthropic."), (0.0, 0.0))
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000
