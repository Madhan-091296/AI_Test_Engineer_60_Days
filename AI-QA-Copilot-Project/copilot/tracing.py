"""Observability (Module 10): every LLM call becomes one JSON line with latency, tokens, cost and prompt version."""
import json
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from copilot import config


class Tracer:
    def __init__(self, path: Path | None = None):
        self.path = Path(path or config.TRACE_FILE)

    def record(self, **event):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        event.setdefault("id", uuid.uuid4().hex[:12])
        event.setdefault("time", datetime.now(timezone.utc).isoformat(timespec="seconds"))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, default=str) + "\n")

    @contextmanager
    def span(self, name: str, **attrs):
        """Times a block; the block fills `span` with tokens, model, etc. Errors are recorded, then re-raised."""
        span = {"name": name, **attrs}
        started = time.perf_counter()
        try:
            yield span
            span["status"] = "ok"
        except Exception as error:
            span["status"] = "error"
            span["error"] = f"{type(error).__name__}: {error}"[:300]
            raise
        finally:
            span["latency_ms"] = round((time.perf_counter() - started) * 1000)
            self.record(**span)

    def read(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]


def summarise(events: list[dict]) -> dict:
    """Cost and latency per feature: the numbers a team watches in production."""
    by_name: dict[str, dict] = {}
    for e in events:
        s = by_name.setdefault(e["name"], {"calls": 0, "errors": 0, "cost_usd": 0.0, "latencies": [], "tokens": 0})
        s["calls"] += 1
        s["errors"] += e.get("status") == "error"
        s["cost_usd"] += e.get("cost_usd", 0.0)
        s["tokens"] += e.get("input_tokens", 0) + e.get("output_tokens", 0)
        s["latencies"].append(e.get("latency_ms", 0))
    for s in by_name.values():
        lat = sorted(s.pop("latencies"))
        s["p50_ms"] = lat[len(lat) // 2]
        s["p95_ms"] = lat[min(len(lat) - 1, round(0.95 * (len(lat) - 1)))]
        s["cost_usd"] = round(s["cost_usd"], 5)
    return by_name
