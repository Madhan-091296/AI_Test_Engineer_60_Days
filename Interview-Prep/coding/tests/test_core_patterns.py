"""Tests for patterns 1-6. In an interview, say these cases out loud before you code:
empty input, one item, duplicates, negatives, no answer, and the biggest input you expect."""
import pytest

from problems.p01_arrays_hashing import (contains_duplicate, group_anagrams, longest_consecutive,
                                         product_except_self, top_k_frequent, two_sum)
from problems.p02_two_pointers_sliding_window import (is_palindrome, longest_unique_substring,
                                                      max_failures_in_window, merge_sorted, three_sum)
from problems.p03_stack_binary_search import (MinStack, binary_search, days_until_warmer, first_bad_build,
                                              search_rotated, valid_brackets)
from problems.p04_linked_lists_trees import (build_list, build_tree, has_cycle, is_valid_bst, level_order,
                                             max_depth, merge_two_lists, reverse_list, to_values)
from problems.p05_graphs import count_islands, shortest_path_steps, test_execution_order
from problems.p06_dp_intervals_heaps import (climb_stairs, coin_change, edit_distance, k_slowest,
                                             longest_common_subsequence, merge_intervals, merge_sorted_logs,
                                             min_parallel_workers)


# ---------- 1. arrays and hashing
@pytest.mark.parametrize("nums, target, expected", [
    ([2, 7, 11, 15], 9, (0, 1)), ([3, 3], 6, (0, 1)), ([-1, -2, -3, -4], -6, (1, 3)),
    ([1, 2], 7, None), ([], 1, None), ([5], 10, None),
])
def test_two_sum(nums, target, expected):
    assert two_sum(nums, target) == expected


def test_contains_duplicate():
    assert contains_duplicate(["TC-1", "TC-2", "TC-1"]) and not contains_duplicate([]) and not contains_duplicate([1, 2])


def test_group_anagrams():
    assert group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]) == [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
    assert group_anagrams([""]) == [[""]] and group_anagrams([]) == []


def test_top_k_frequent():
    errors = ["timeout", "500", "timeout", "404", "500", "timeout"]
    assert top_k_frequent(errors, 2) == ["timeout", "500"]
    assert top_k_frequent(errors, 10) == ["timeout", "500", "404"]


@pytest.mark.parametrize("nums, expected", [
    ([1, 2, 3, 4], [24, 12, 8, 6]), ([-1, 1, 0, -3, 3], [0, 0, 9, 0, 0]), ([0, 0], [0, 0]), ([5], [1]),
])
def test_product_except_self(nums, expected):
    assert product_except_self(nums) == expected


@pytest.mark.parametrize("nums, expected", [([100, 4, 200, 1, 3, 2], 4), ([], 0), ([7], 1), ([1, 2, 2, 3], 3), ([-1, 0, 1], 3)])
def test_longest_consecutive(nums, expected):
    assert longest_consecutive(nums) == expected


# ---------- 2. two pointers and sliding window
@pytest.mark.parametrize("text, expected", [
    ("A man, a plan, a canal: Panama", True), ("race a car", False), ("", True), (".,", True), ("0P", False),
])
def test_is_palindrome(text, expected):
    assert is_palindrome(text) is expected


def test_three_sum():
    assert three_sum([-1, 0, 1, 2, -1, -4]) == [[-1, -1, 2], [-1, 0, 1]]
    assert three_sum([0, 0, 0, 0]) == [[0, 0, 0]] and three_sum([1, 2]) == []


def test_merge_sorted():
    assert merge_sorted([1, 3, 5], [2, 2, 6]) == [1, 2, 2, 3, 5, 6] and merge_sorted([], [1]) == [1]


@pytest.mark.parametrize("s, expected", [("abcabcbb", 3), ("bbbbb", 1), ("pwwkew", 3), ("", 0), ("abba", 2), (" ", 1)])
def test_longest_unique_substring(s, expected):
    assert longest_unique_substring(s) == expected


@pytest.mark.parametrize("times, window, expected", [
    ([1, 2, 3, 10, 11], 5, 3), ([], 5, 0), ([4], 0, 1), ([1, 6], 5, 2), ([1, 7], 5, 1), ([5, 5, 5], 0, 3),
])
def test_max_failures_in_window(times, window, expected):
    assert max_failures_in_window(times, window) == expected


# ---------- 3. stack and binary search
@pytest.mark.parametrize("s, expected", [
    ("()[]{}", True), ("([)]", False), ("{[]}", True), ("(", False), (")", False), ("", True),
    ('{"a": [1, 2]}', True), ('{"a": [1, 2}', False),
])
def test_valid_brackets(s, expected):
    assert valid_brackets(s) is expected


def test_days_until_warmer():
    assert days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
    assert days_until_warmer([]) == [] and days_until_warmer([30, 30]) == [0, 0]


def test_min_stack():
    s = MinStack()
    for v in (5, 3, 7, 3):
        s.push(v)
    assert s.get_min() == 3
    s.pop(); s.pop()
    assert s.get_min() == 3 and s.top() == 3
    s.pop()
    assert s.get_min() == 5
    s.pop()
    with pytest.raises(IndexError):
        s.pop()


@pytest.mark.parametrize("nums, target, expected", [([1, 3, 5, 7], 7, 3), ([1, 3, 5, 7], 1, 0), ([1, 3], 2, -1), ([], 1, -1)])
def test_binary_search(nums, target, expected):
    assert binary_search(nums, target) == expected


@pytest.mark.parametrize("n, first_bad", [(100, 37), (1, 1), (10, 10), (10, -1), (2**31, 123_456_789)])
def test_first_bad_build_uses_log_n_calls(n, first_bad):
    calls = []

    def is_bad(build):
        calls.append(build)
        return first_bad != -1 and build >= first_bad
    assert first_bad_build(n, is_bad) == first_bad
    assert len(calls) <= n.bit_length() + 1


@pytest.mark.parametrize("nums, target, expected", [
    ([4, 5, 6, 7, 0, 1, 2], 0, 4), ([4, 5, 6, 7, 0, 1, 2], 3, -1), ([1], 1, 0), ([3, 1], 1, 1), ([5, 1, 3], 5, 0),
])
def test_search_rotated(nums, target, expected):
    assert search_rotated(nums, target) == expected


# ---------- 4. linked lists and trees
def test_reverse_list():
    assert to_values(reverse_list(build_list([1, 2, 3]))) == [3, 2, 1]
    assert reverse_list(None) is None and to_values(reverse_list(build_list([1]))) == [1]


def test_has_cycle():
    head = build_list([1, 2, 3, 4])
    assert not has_cycle(head) and not has_cycle(None)
    head.next.next.next.next = head.next
    assert has_cycle(head)


def test_merge_two_lists():
    assert to_values(merge_two_lists(build_list([1, 2, 4]), build_list([1, 3, 4]))) == [1, 1, 2, 3, 4, 4]
    assert to_values(merge_two_lists(None, build_list([0]))) == [0]


def test_tree_depth_and_levels():
    root = build_tree([3, 9, 20, None, None, 15, 7])
    assert max_depth(root) == 3 and level_order(root) == [[3], [9, 20], [15, 7]]
    assert max_depth(None) == 0 and level_order(None) == []


@pytest.mark.parametrize("values, expected", [
    ([2, 1, 3], True), ([5, 1, 4, None, None, 3, 6], False),
    ([5, 4, 6, None, None, 3, 7], False),       # 3 is below the root: the classic trap
    ([2, 2, 2], False), ([], True),
])
def test_is_valid_bst(values, expected):
    assert is_valid_bst(build_tree(values)) is expected


# ---------- 5. graphs
def test_count_islands():
    grid = [list("11000"), list("11000"), list("00100"), list("00011")]
    assert count_islands(grid) == 3 and count_islands([]) == 0
    assert grid[0] == list("11000")             # input not modified


def test_count_islands_large_grid_has_no_recursion_limit():
    assert count_islands([["1"] * 300 for _ in range(300)]) == 1


def test_shortest_path_steps():
    maze = ["..#.", "..#.", "....", "#..."]
    assert shortest_path_steps(maze, (0, 0), (0, 3)) == 7
    assert shortest_path_steps([".#", "#."], (0, 0), (1, 1)) == -1
    assert shortest_path_steps(["."], (0, 0), (0, 0)) == 0


def test_execution_order_respects_dependencies():
    deps = {"checkout": ["login", "cart"], "cart": ["login"], "logout": ["login"]}
    order = test_execution_order(deps)
    assert order == ["login", "cart", "checkout", "logout"]
    for test, needs in deps.items():
        assert all(order.index(n) < order.index(test) for n in needs)


def test_execution_order_reports_a_cycle():
    with pytest.raises(ValueError, match="a, b"):
        test_execution_order({"a": ["b"], "b": ["a"], "c": []})


# ---------- 6. dynamic programming, intervals, heaps
@pytest.mark.parametrize("n, ways", [(0, 1), (1, 1), (2, 2), (3, 3), (5, 8), (45, 1836311903)])
def test_climb_stairs(n, ways):
    assert climb_stairs(n) == ways


@pytest.mark.parametrize("coins, amount, expected", [([1, 2, 5], 11, 3), ([2], 3, -1), ([1], 0, 0), ([186, 419, 83, 408], 6249, 20)])
def test_coin_change(coins, amount, expected):
    assert coin_change(coins, amount) == expected


@pytest.mark.parametrize("a, b, lcs, dist", [("abcde", "ace", 3, 2), ("abc", "abc", 3, 0), ("", "abc", 0, 3), ("kitten", "sitting", 4, 3)])
def test_lcs_and_edit_distance(a, b, lcs, dist):
    assert longest_common_subsequence(a, b) == lcs and edit_distance(a, b) == dist


@pytest.mark.parametrize("intervals, expected", [
    ([[1, 3], [2, 6], [8, 10], [15, 18]], [[1, 6], [8, 10], [15, 18]]), ([[1, 4], [4, 5]], [[1, 5]]),
    ([[5, 6], [1, 10]], [[1, 10]]), ([], []),
])
def test_merge_intervals(intervals, expected):
    assert merge_intervals(intervals) == expected


@pytest.mark.parametrize("runs, workers", [([(0, 30), (5, 10), (15, 20)], 2), ([(0, 5), (5, 10)], 1), ([], 0), ([(1, 4)] * 3, 3)])
def test_min_parallel_workers(runs, workers):
    assert min_parallel_workers(runs) == workers


def test_k_slowest_and_merge_logs():
    assert k_slowest({"a": 1.0, "b": 9.5, "c": 3.2}, 2) == ["b", "c"]
    merged = merge_sorted_logs([(1, "api up"), (5, "api slow")], [(2, "db up"), (3, "db lock")])
    assert [t for t, _ in merged] == [1, 2, 3, 5]
