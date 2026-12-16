"""Prompts are versioned files, not strings buried in code (Module 2).
Each file in copilot/prompts/ starts with a line `version: N`; the rest is the prompt text."""
from functools import lru_cache

from copilot import config


@lru_cache(maxsize=None)
def load(name: str) -> tuple[str, str]:
    """Return (version, text) for copilot/prompts/<name>.md."""
    raw = (config.PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")
    first, _, rest = raw.partition("\n")
    if not first.startswith("version:"):
        raise ValueError(f"Prompt {name} must start with 'version: N'")
    return first.split(":", 1)[1].strip(), rest.strip()


def render(name: str, **values) -> tuple[str, str]:
    """Fill {placeholders}. Returns (version, text)."""
    version, text = load(name)
    return version, text.format(**values) if values else text
