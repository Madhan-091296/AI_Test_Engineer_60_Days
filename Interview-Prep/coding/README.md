# Coding Track: Data Structures and Algorithms for Testers

41 problems grouped into 7 patterns. Each solution in `problems/` has the problem statement, an example, the approach and its time and space complexity in the docstring. `tests/` has 110 tests, written the way an interviewer hopes a tester will think: edge cases first.

```bash
pip install pytest
pytest -q                     # from this folder
pytest -q -k sliding          # one pattern
```

## How to answer a coding question (45 minutes)

| Minutes | Step | What you say |
| --- | --- | --- |
| 0-5 | Restate and clarify | "So the input is ... and I return ... Can the list be empty? Are there duplicates? How large can n be?" |
| 5-8 | Examples, including edge cases | Work one normal example and one edge case by hand |
| 8-12 | Brute force | "The simple way is two loops, O(n²). That works, but we can do better." |
| 12-17 | Better approach | Name the pattern: "I'll use a hash map so each lookup is O(1)." Agree it with the interviewer before coding |
| 17-32 | Code | Clear names, small helpers, talk while you type |
| 32-40 | Test | Walk through your examples; then the edge cases. Fix bugs calmly |
| 40-45 | Complexity and follow-ups | Time and space; what changes if the input doesn't fit in memory, or arrives as a stream |

Testers have an edge in the last ten minutes: an interviewer remembers the candidate who found their own off-by-one error.

## Big-O in one table

| Complexity | Name | Example | n = 1,000,000 is... |
| --- | --- | --- | --- |
| O(1) | Constant | dict lookup | instant |
| O(log n) | Logarithmic | binary search | ~20 steps |
| O(n) | Linear | one pass over a list | fine |
| O(n log n) | Linearithmic | sorting | fine |
| O(n²) | Quadratic | two nested loops | ~10¹² steps: too slow |
| O(2ⁿ) | Exponential | all subsets | impossible beyond n ≈ 30 |

Python costs worth knowing: `x in list` is O(n), `x in set` and `x in dict` are O(1) on average, `list.pop(0)` is O(n) (use `collections.deque`), `sorted()` is O(n log n), string `+=` in a loop can be O(n²) (use `"".join`).

## The problems

| # | Problem | Pattern | Level | File |
| --- | --- | --- | --- | --- |
| 1 | Two sum | Hashing | Easy | [p01](problems/p01_arrays_hashing.py) |
| 2 | Contains duplicate (duplicate test ids) | Hashing | Easy | p01 |
| 3 | Group anagrams | Hashing | Medium | p01 |
| 4 | Top k frequent (most common errors) | Hashing, counting | Medium | p01 |
| 5 | Product of array except self | Prefix/suffix | Medium | p01 |
| 6 | Longest consecutive sequence | Hashing | Medium | p01 |
| 7 | Valid palindrome | Two pointers | Easy | [p02](problems/p02_two_pointers_sliding_window.py) |
| 8 | Three sum | Sort + two pointers | Medium | p02 |
| 9 | Merge two sorted lists | Two pointers | Easy | p02 |
| 10 | Longest substring without repeats | Sliding window | Medium | p02 |
| 11 | Most failures in any time window (alerting) | Sliding window | Medium | p02 |
| 12 | Valid brackets (broken JSON check) | Stack | Easy | [p03](problems/p03_stack_binary_search.py) |
| 13 | Days until warmer | Monotonic stack | Medium | p03 |
| 14 | Min stack | Stack design | Medium | p03 |
| 15 | Binary search | Binary search | Easy | p03 |
| 16 | First bad build (git bisect) | Binary search | Easy | p03 |
| 17 | Search a rotated sorted list | Binary search | Medium | p03 |
| 18 | Reverse a linked list | Pointers | Easy | [p04](problems/p04_linked_lists_trees.py) |
| 19 | Detect a cycle | Fast and slow pointers | Easy | p04 |
| 20 | Merge two sorted linked lists | Pointers | Easy | p04 |
| 21 | Maximum depth of a tree | Recursion | Easy | p04 |
| 22 | Level-order traversal | BFS | Medium | p04 |
| 23 | Validate a binary search tree | Recursion with bounds | Medium | p04 |
| 24 | Number of islands | DFS on a grid | Medium | [p05](problems/p05_graphs.py) |
| 25 | Shortest path in a maze | BFS | Medium | p05 |
| 26 | Test execution order from dependencies | Topological sort | Medium | p05 |
| 27 | Climbing stairs | DP | Easy | [p06](problems/p06_dp_intervals_heaps.py) |
| 28 | Coin change | DP | Medium | p06 |
| 29 | Longest common subsequence (how diff works) | DP | Medium | p06 |
| 30 | Edit distance (near-duplicate bug titles) | DP | Medium | p06 |
| 31 | Merge intervals (outage windows) | Sort + sweep | Medium | p06 |
| 32 | Minimum CI workers (meeting rooms) | Heap | Medium | p06 |
| 33 | k slowest tests | Heap | Easy | p06 |
| 34 | Merge sorted logs from many services | Heap merge | Medium | p06 |
| 35 | Summarise a log file | Parsing, counting | Medium | [p07](problems/p07_tester_problems.py) |
| 36 | Find flaky tests from run history | Hashing | Medium | p07 |
| 37 | JSON diff with paths (contract tests) | Recursion | Medium | p07 |
| 38 | Compare version strings | Parsing | Easy | p07 |
| 39 | LRU cache | Design: OrderedDict | Medium | p07 |
| 40 | Rate limiter with an injectable clock | Design: sliding log | Medium | p07 |
| 41 | Retry with exponential backoff | Design, error handling | Medium | p07 |

## Recognise the pattern from the question

| If the question says... | Think of |
| --- | --- |
| "find a pair / have we seen this before / count" | Hash map or set |
| "sorted array", "find the first/last that...", "minimum value that works" | Binary search |
| "contiguous subarray / substring", "within k", "longest/shortest window" | Sliding window |
| "matching pairs", "undo", "next greater" | Stack |
| "shortest steps", "level by level" | BFS |
| "all connected", "count groups" | DFS or union-find |
| "order with dependencies", "can all be finished" | Topological sort |
| "number of ways", "minimum cost", "choices at each step" | Dynamic programming |
| "overlapping ranges", "how many at the same time" | Sort by start, then sweep or heap |
| "top k", "k-th largest", "merge k sorted" | Heap |

## Exercises

1. For every file, add one edge case the tests do not cover yet, predict the result, then run it.
2. Rewrite `top_k_frequent` with a heap so it is O(n log k), and keep the tests green.
3. `json_diff` compares lists by position. Add an option to compare a list of objects by an `id` key, with tests.
4. `RateLimiter` stores every call. Write a fixed-window version and a test that shows the burst at the window edge that the sliding version prevents.
5. Time yourself: pick two random problems you have not looked at for a week and solve both in 60 minutes.
