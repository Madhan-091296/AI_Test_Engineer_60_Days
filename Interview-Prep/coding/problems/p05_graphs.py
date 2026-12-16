"""Pattern 5: graphs. BFS for shortest steps, DFS for "visit everything connected", topological sort for order."""
from collections import deque


def count_islands(grid: list[list[str]]) -> int:
    """Count groups of "1" cells connected up/down/left/right. Time O(rows * cols).
    Uses an explicit stack (no recursion limit problems on big grids). Does not modify the input."""
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen = set()
    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:
                islands += 1
                stack = [(r, c)]
                seen.add((r, c))
                while stack:
                    y, x = stack.pop()
                    for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == "1" and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            stack.append((ny, nx))
    return islands


def shortest_path_steps(grid: list[str], start: tuple[int, int], goal: tuple[int, int]) -> int:
    """Fewest moves from start to goal in a grid where '#' is a wall; -1 if unreachable.
    BFS: the first time we reach a cell is the shortest way. Time O(rows * cols)."""
    rows, cols = len(grid), len(grid[0])
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        (r, c), steps = queue.popleft()
        if (r, c) == goal:
            return steps
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append(((nr, nc), steps + 1))
    return -1


def test_execution_order(depends_on: dict[str, list[str]]) -> list[str]:
    """Tester problem: tests with dependencies ("checkout" needs "login"). Return an order that runs
    every test after its dependencies; raise ValueError on a cycle. Ties: alphabetical, so the
    output is deterministic (a test of this function needs that).
    Kahn's algorithm: repeatedly run a test with no unmet dependencies. Time O(V + E)."""
    import heapq
    tests = set(depends_on) | {d for deps in depends_on.values() for d in deps}
    waiting_on = {t: set(depends_on.get(t, [])) for t in tests}
    unlocks: dict[str, list[str]] = {t: [] for t in tests}
    for t, deps in waiting_on.items():
        for d in deps:
            unlocks[d].append(t)
    ready = [t for t, deps in waiting_on.items() if not deps]
    heapq.heapify(ready)
    order = []
    while ready:
        t = heapq.heappop(ready)
        order.append(t)
        for nxt in unlocks[t]:
            waiting_on[nxt].discard(t)
            if not waiting_on[nxt]:
                heapq.heappush(ready, nxt)
    if len(order) != len(tests):
        stuck = sorted(t for t, deps in waiting_on.items() if deps)
        raise ValueError(f"Dependency cycle among: {', '.join(stuck)}")
    return order


test_execution_order.__test__ = False   # tell pytest this is not a test function
