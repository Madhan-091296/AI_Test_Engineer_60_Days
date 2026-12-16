"""Pattern 3: stacks (match, undo, "next greater") and binary search (halve the search space)."""
from typing import Callable


def valid_brackets(s: str) -> bool:
    """True if (), [] and {} are balanced and correctly nested. Other characters are ignored.
    Tester use: a quick check for broken JSON or templates. Time O(n), space O(n)."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack


def days_until_warmer(temps: list[int]) -> list[int]:
    """For each day, how many days until a warmer one (0 if none). Monotonic stack of indexes still
    waiting for an answer. Time O(n), space O(n)."""
    out = [0] * len(temps)
    waiting: list[int] = []
    for i, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:
            j = waiting.pop()
            out[j] = i - j
        waiting.append(i)
    return out


class MinStack:
    """push, pop, top and get_min, all O(1). Each entry stores the minimum so far."""

    def __init__(self):
        self._items: list[tuple[int, int]] = []

    def push(self, value: int) -> None:
        current_min = min(value, self._items[-1][1]) if self._items else value
        self._items.append((value, current_min))

    def pop(self) -> int:
        if not self._items:
            raise IndexError("pop from empty MinStack")
        return self._items.pop()[0]

    def top(self) -> int:
        return self._items[-1][0]

    def get_min(self) -> int:
        return self._items[-1][1]


def binary_search(nums: list[int], target: int) -> int:
    """Index of target in a sorted list, or -1. Time O(log n), space O(1)."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def first_bad_build(n: int, is_bad: Callable[[int], bool]) -> int:
    """Tester problem (this is `git bisect`): builds 1..n, all good up to some build, all bad after.
    Return the first bad build using as few is_bad calls as possible, or -1 if none is bad.
    Time O(log n) calls."""
    lo, hi, answer = 1, n, -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if is_bad(mid):
            answer, hi = mid, mid - 1
        else:
            lo = mid + 1
    return answer


def search_rotated(nums: list[int], target: int) -> int:
    """Search a sorted list that was rotated, e.g. [4,5,6,7,0,1,2], with unique values. Index or -1.
    Approach: one half is always sorted; check whether the target lies in it. Time O(log n)."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:                 # left half sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                     # right half sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
