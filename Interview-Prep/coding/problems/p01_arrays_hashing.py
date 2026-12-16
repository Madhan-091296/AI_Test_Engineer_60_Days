"""Pattern 1: arrays and hashing. A dict or set turns "search again for each item" (O(n^2)) into one pass (O(n))."""
from collections import Counter, defaultdict


def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    """Return indexes (i, j), i < j, of two numbers adding up to target, or None.
    Example: [2, 7, 11, 15], 9 -> (0, 1).
    Approach: remember each value's index; for each number, look up target - number.
    Time O(n), space O(n)."""
    seen: dict[int, int] = {}
    for j, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], j
        seen[n] = j
    return None


def contains_duplicate(items: list) -> bool:
    """True if any value appears twice. Tester use: duplicate test ids, duplicate order numbers.
    Time O(n), space O(n)."""
    return len(set(items)) != len(items)


def group_anagrams(words: list[str]) -> list[list[str]]:
    """Group words that are anagrams. Example: ["eat","tea","tan","ate","nat","bat"]
    -> [["eat","tea","ate"], ["tan","nat"], ["bat"]] (groups in first-seen order).
    Approach: the sorted letters are the key. Time O(n * k log k), space O(n * k)."""
    groups: dict[str, list[str]] = defaultdict(list)
    for w in words:
        groups["".join(sorted(w))].append(w)
    return list(groups.values())


def top_k_frequent(items: list, k: int) -> list:
    """The k most frequent values, most frequent first (ties: first seen first).
    Tester use: the 3 most common error messages in a log.
    Time O(n log n) with sorting; O(n log k) with a heap. Space O(n)."""
    return [value for value, _ in Counter(items).most_common(k)]


def product_except_self(nums: list[int]) -> list[int]:
    """out[i] = product of every number except nums[i], without division.
    Approach: prefix products from the left, then multiply by suffix products from the right.
    Time O(n), space O(1) besides the output."""
    out = [1] * len(nums)
    prefix = 1
    for i, n in enumerate(nums):
        out[i] = prefix
        prefix *= n
    suffix = 1
    for i in range(len(nums) - 1, -1, -1):
        out[i] *= suffix
        suffix *= nums[i]
    return out


def longest_consecutive(nums: list[int]) -> int:
    """Length of the longest run of consecutive integers, in any order. [100, 4, 200, 1, 3, 2] -> 4.
    Approach: a set; only start counting at numbers with no left neighbour. Time O(n), space O(n)."""
    values = set(nums)
    best = 0
    for n in values:
        if n - 1 not in values:
            length = 1
            while n + length in values:
                length += 1
            best = max(best, length)
    return best
