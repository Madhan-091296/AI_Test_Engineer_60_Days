"""Pattern 4: linked lists (pointer rewiring) and trees (recursion, BFS by level)."""
from collections import deque
from dataclasses import dataclass


@dataclass
class ListNode:
    val: int
    next: "ListNode | None" = None


def build_list(values: list[int]) -> ListNode | None:
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def to_values(head: ListNode | None) -> list[int]:
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def reverse_list(head: ListNode | None) -> ListNode | None:
    """Reverse in place. Time O(n), space O(1)."""
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev


def has_cycle(head: ListNode | None) -> bool:
    """Floyd's tortoise and hare: the fast pointer meets the slow one only if there is a loop.
    Time O(n), space O(1)."""
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False


def merge_two_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    """Merge two sorted lists by relinking nodes. Time O(n + m), space O(1)."""
    dummy = tail = ListNode(0)
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


@dataclass
class TreeNode:
    val: int
    left: "TreeNode | None" = None
    right: "TreeNode | None" = None


def build_tree(values: list) -> TreeNode | None:
    """Build from level order with None for gaps, e.g. [3, 9, 20, None, None, 15, 7]."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue, i = deque([root]), 1
    while queue and i < len(values):
        node = queue.popleft()
        for side in ("left", "right"):
            if i < len(values) and values[i] is not None:
                child = TreeNode(values[i])
                setattr(node, side, child)
                queue.append(child)
            i += 1
    return root


def max_depth(root: TreeNode | None) -> int:
    """Time O(n), space O(height)."""
    return 0 if root is None else 1 + max(max_depth(root.left), max_depth(root.right))


def level_order(root: TreeNode | None) -> list[list[int]]:
    """Values level by level, left to right. BFS with a queue. Time O(n), space O(width)."""
    if not root:
        return []
    out, queue = [], deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            queue.extend(child for child in (node.left, node.right) if child)
        out.append(level)
    return out


def is_valid_bst(root: TreeNode | None, low: float = float("-inf"), high: float = float("inf")) -> bool:
    """Every node must be strictly between the bounds set by its ancestors (checking only the
    direct children is the classic wrong answer). Time O(n), space O(height)."""
    if root is None:
        return True
    if not low < root.val < high:
        return False
    return is_valid_bst(root.left, low, root.val) and is_valid_bst(root.right, root.val, high)
