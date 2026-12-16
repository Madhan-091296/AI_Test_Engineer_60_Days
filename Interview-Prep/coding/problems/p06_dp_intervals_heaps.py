"""Pattern 6: dynamic programming (reuse answers to smaller problems), intervals (sort by start),
heaps (keep the best k, or merge sorted streams)."""
import heapq
from typing import Iterable


def climb_stairs(n: int) -> int:
    """Ways to climb n steps taking 1 or 2 at a time. ways(n) = ways(n-1) + ways(n-2).
    Time O(n), space O(1)."""
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def coin_change(coins: list[int], amount: int) -> int:
    """Fewest coins to make amount, or -1. best[x] = 1 + min(best[x - coin]).
    Time O(amount * len(coins)), space O(amount)."""
    INF = amount + 1
    best = [0] + [INF] * amount
    for x in range(1, amount + 1):
        for coin in coins:
            if coin <= x:
                best[x] = min(best[x], best[x - coin] + 1)
    return best[amount] if best[amount] != INF else -1


def longest_common_subsequence(a: str, b: str) -> int:
    """Length of the LCS. This is the heart of diff tools (and so of snapshot and golden-file tests).
    Time O(n * m), space O(m) with a rolling row."""
    prev = [0] * (len(b) + 1)
    for ch in a:
        cur = [0]
        for j, other in enumerate(b, 1):
            cur.append(prev[j - 1] + 1 if ch == other else max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def edit_distance(a: str, b: str) -> int:
    """Minimum inserts, deletes and replacements to turn a into b (Levenshtein). Used in fuzzy
    matching, e.g. grouping near-duplicate bug titles. Time O(n * m), space O(m)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """Merge overlapping [start, end] intervals (touching counts as overlapping).
    Tester use: merging maintenance windows or outage periods. Time O(n log n)."""
    out: list[list[int]] = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def min_parallel_workers(test_runs: list[tuple[int, int]]) -> int:
    """Tester problem: each test must run in [start, end). How many CI workers are needed so no two
    tests share a worker at the same time? (The "meeting rooms" problem.)
    Approach: sort by start; a min-heap of end times frees workers. Time O(n log n)."""
    ends: list[int] = []
    for start, end in sorted(test_runs):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)


def k_slowest(durations: dict[str, float], k: int) -> list[str]:
    """Names of the k slowest tests, slowest first. heapq.nlargest is O(n log k)."""
    return [name for name, _ in heapq.nlargest(k, durations.items(), key=lambda kv: kv[1])]


def merge_sorted_logs(*logs: Iterable[tuple[int, str]]) -> list[tuple[int, str]]:
    """Merge several logs, each already sorted by timestamp, into one sorted log (e.g. one per
    service). heapq.merge keeps only one item per log in memory. Time O(N log k)."""
    return list(heapq.merge(*logs, key=lambda entry: entry[0]))
