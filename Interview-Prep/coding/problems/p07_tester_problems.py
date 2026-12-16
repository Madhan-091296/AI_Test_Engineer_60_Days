"""Pattern 7: problems product companies like to give QA and SDET candidates. They test the same
patterns (hashing, sorting, recursion, design) on data a tester actually meets."""
import re
import time
from collections import Counter, OrderedDict, defaultdict, deque

LOG_LINE = re.compile(r"^(?P<ts>\S+ \S+) (?P<level>DEBUG|INFO|WARN|ERROR) \[(?P<service>[\w-]+)\] (?P<msg>.*)$")


def summarise_log(lines: list[str], top: int = 3) -> dict:
    """Count lines by level, find the most common ERROR messages and the service with most errors.
    Lines that do not match the format are counted as 'unparsed', never silently dropped.
    Numbers inside messages are replaced by N, so 'order 123 failed' and 'order 456 failed' group."""
    levels: Counter = Counter()
    errors: Counter = Counter()
    by_service: Counter = Counter()
    unparsed = 0
    for line in lines:
        m = LOG_LINE.match(line.strip())
        if not m:
            unparsed += 1
            continue
        levels[m["level"]] += 1
        if m["level"] == "ERROR":
            errors[re.sub(r"\d+", "N", m["msg"])] += 1
            by_service[m["service"]] += 1
    return {"levels": dict(levels), "top_errors": errors.most_common(top),
            "noisiest_service": by_service.most_common(1)[0][0] if by_service else None,
            "unparsed": unparsed}


def find_flaky_tests(runs: list[dict]) -> list[str]:
    """runs: [{"test": "test_login", "commit": "a1", "outcome": "pass"|"fail"}, ...]
    A test is flaky if it both passed and failed on the SAME commit (same code, different result).
    A test that fails on a new commit and keeps failing is a regression, not flaky. Sorted output."""
    outcomes: dict[tuple[str, str], set[str]] = defaultdict(set)
    for r in runs:
        outcomes[(r["test"], r["commit"])].add(r["outcome"])
    return sorted({test for (test, _), seen in outcomes.items() if {"pass", "fail"} <= seen})


def json_diff(expected, actual, path: str = "$") -> list[str]:
    """List every difference between two JSON-like values with its path, e.g.
    "$.items[1].price: 9.99 != 10.99", "$.coupon: missing", "$.debug: unexpected".
    Used in API contract and snapshot tests. Lists are compared by position."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        diffs = []
        for key in expected:
            if key not in actual:
                diffs.append(f"{path}.{key}: missing")
            else:
                diffs += json_diff(expected[key], actual[key], f"{path}.{key}")
        diffs += [f"{path}.{key}: unexpected" for key in actual if key not in expected]
        return diffs
    if isinstance(expected, list) and isinstance(actual, list):
        diffs = [d for i, (e, a) in enumerate(zip(expected, actual)) for d in json_diff(e, a, f"{path}[{i}]")]
        if len(expected) != len(actual):
            diffs.append(f"{path}: length {len(expected)} != {len(actual)}")
        return diffs
    if type(expected) is not type(actual) or expected != actual:   # 1 vs True vs "1" are all different
        return [f"{path}: {expected!r} != {actual!r}"]
    return []


def compare_versions(a: str, b: str) -> int:
    """Compare dotted versions: -1 if a < b, 0 if equal, 1 if a > b. "1.10" > "1.9"; "1.0" == "1".
    The string comparison "1.10" < "1.9" is the bug this question is about."""
    pa, pb = [int(x) for x in a.split(".")], [int(x) for x in b.split(".")]
    width = max(len(pa), len(pb))
    pa += [0] * (width - len(pa))
    pb += [0] * (width - len(pb))
    return (pa > pb) - (pa < pb)


class LRUCache:
    """get and put in O(1); when full, evict the least recently used key. get returns -1 if missing."""

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self._data: OrderedDict = OrderedDict()

    def get(self, key):
        if key not in self._data:
            return -1
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key, value) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)


class RateLimiter:
    """Allow at most `limit` calls per client in any rolling `window` seconds (sliding log).
    The clock is injectable, so tests control time instead of sleeping."""

    def __init__(self, limit: int, window: float, clock=time.monotonic):
        self.limit, self.window, self.clock = limit, window, clock
        self._calls: dict[str, deque] = defaultdict(deque)

    def allow(self, client: str) -> bool:
        now = self.clock()
        calls = self._calls[client]
        while calls and now - calls[0] >= self.window:
            calls.popleft()
        if len(calls) < self.limit:
            calls.append(now)
            return True
        return False


def retry(func, attempts: int = 3, base_delay: float = 0.1, retry_on=(ConnectionError, TimeoutError),
          sleep=time.sleep):
    """Call func; on a retryable error wait base_delay * 2**n and try again (exponential backoff).
    Any other error, or the last failure, is raised. `sleep` is injectable for tests."""
    for n in range(attempts):
        try:
            return func()
        except retry_on:
            if n == attempts - 1:
                raise
            sleep(base_delay * 2 ** n)
