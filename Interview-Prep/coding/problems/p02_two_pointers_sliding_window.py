"""Pattern 2: two pointers and sliding windows. Move two indexes instead of trying every pair or every range."""


def is_palindrome(text: str) -> bool:
    """Ignore case and anything that is not a letter or digit. "A man, a plan, a canal: Panama" -> True.
    Approach: pointers from both ends, skipping non-alphanumerics. Time O(n), space O(1)."""
    i, j = 0, len(text) - 1
    while i < j:
        if not text[i].isalnum():
            i += 1
        elif not text[j].isalnum():
            j -= 1
        elif text[i].lower() != text[j].lower():
            return False
        else:
            i, j = i + 1, j - 1
    return True


def three_sum(nums: list[int]) -> list[list[int]]:
    """All unique triplets summing to zero, each sorted, list sorted.
    Approach: sort; fix one number; two pointers for the rest; skip duplicates. Time O(n^2), space O(1) extra."""
    nums = sorted(nums)
    out = []
    for i in range(len(nums) - 2):
        if i and nums[i] == nums[i - 1]:
            continue
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            s = nums[i] + nums[lo] + nums[hi]
            if s < 0:
                lo += 1
            elif s > 0:
                hi -= 1
            else:
                out.append([nums[i], nums[lo], nums[hi]])
                lo += 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
                hi -= 1
    return out


def merge_sorted(a: list[int], b: list[int]) -> list[int]:
    """Merge two sorted lists into one sorted list. Time O(n + m), space O(n + m)."""
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    return out + a[i:] + b[j:]


def longest_unique_substring(s: str) -> int:
    """Length of the longest substring without repeated characters. "abcabcbb" -> 3.
    Approach: a window [left, right]; when a character repeats inside it, move left past the old one.
    Time O(n), space O(alphabet)."""
    last: dict[str, int] = {}
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best


def max_failures_in_window(failure_times: list[int], window_seconds: int) -> int:
    """Tester problem: given sorted timestamps (seconds) of failed requests, return the most failures
    inside any window of `window_seconds` (inclusive of both ends). Used for alert thresholds.
    Example: [1, 2, 3, 10, 11], 5 -> 3.
    Approach: sliding window over the sorted times. Time O(n), space O(1)."""
    left = best = 0
    for right, t in enumerate(failure_times):
        while t - failure_times[left] > window_seconds:
            left += 1
        best = max(best, right - left + 1)
    return best
