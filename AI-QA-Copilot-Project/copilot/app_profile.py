"""Application profiles (Module 4): what the copilot needs to automate ANY web app.

data/app_profiles/<name>.json holds: base_url, allowed_hosts, login_steps, setup_steps, explore_paths,
path_steps (actions that reveal hidden states such as error messages) and
`pages` (the live element map, filled by `python -m copilot.cli explore`). Code generation uses this map, so
generated tests use locators that really exist instead of guessed ones."""
import json

from copilot import config

ACTIONS = {"fill", "click", "press"}


def path_for(name: str):
    return config.APP_PROFILES_DIR / f"{name}.json"


def load_profile(name: str | None = None) -> dict:
    return json.loads(path_for(name or config.APP).read_text(encoding="utf-8"))


def save_profile(profile: dict):
    path_for(profile["name"]).write_text(json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")


def steps_as_code(steps: list[dict]) -> str:
    """Turn profile steps into Playwright (Python) lines for the code-generation prompt."""
    lines = []
    for s in steps:
        if s["action"] not in ACTIONS:
            raise ValueError(f"Unsupported step action: {s['action']}")
        if s["action"] == "click":
            lines.append(f"page.locator({s['locator']!r}).click()")
        else:
            lines.append(f"page.locator({s['locator']!r}).{s['action']}({s['value']!r})")
    return "\n".join(f"    {line}" for line in lines) or "    (no login needed)"


def app_map_text(profile: dict, max_per_page: int = 40) -> str:
    """Compact element map for the prompt: one line per element, grouped by page."""
    if not profile.get("pages"):
        raise ValueError(f"Profile '{profile['name']}' has no element map yet: run `python -m copilot.cli explore`")
    out = []
    for page_path, elements in profile["pages"].items():
        out.append(f"Page {page_path}:")
        for e in elements[:max_per_page]:
            label = f' "{e["label"]}"' if e.get("label") else ""
            out.append(f"  - {e['locator']}  ({e['tag']}{label})")
    return "\n".join(out)
