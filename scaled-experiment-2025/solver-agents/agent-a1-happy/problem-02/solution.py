"""
Merge K Sorted Lists - A Beautiful Heap Application!
=====================================================

Merging K sorted linked lists into one sorted list using a min heap.
This solution is elegant and efficient - O(N log K) time complexity!

Author: Agent A1 (Happy Coding Expert)
"""

import heapq
from typing import List, Optional


class ListNode:
    """Definition for singly-linked list node."""

    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        """String representation for debugging."""
        values = []
        current = self
        while current:
            values.append(str(current.val))
            current = current.next
            if len(values) > 20:  # Prevent infinite loops in display
                values.append("...")
                break
        return " -> ".join(values)

    # Make ListNode comparable for heap operations
    def __lt__(self, other):
        return self.val < other.val

    def __eq__(self, other):
        if not isinstance(other, ListNode):
            return False
        return self.val == other.val


def merge_k_sorted_lists_heap(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Merge K sorted linked lists using a min heap.

    Strategy: Use a min heap to efficiently find the smallest current value
    among all lists. This avoids repeatedly scanning all lists.

    Time Complexity: O(N log K) where N is total nodes, K is number of lists
    Space Complexity: O(K) for the heap

    Args:
        lists: List of heads of K sorted linked lists

    Returns:
        Head of the merged sorted linked list
    """
    if not lists:
        return None

    # Initialize heap with first node of each non-empty list
    min_heap = []
    for i, node in enumerate(lists):
        if node:
            # Store (value, index, node) - index ensures uniqueness for heap
            heapq.heappush(min_heap, (node.val, i, node))

    # Create dummy head for result list
    dummy = ListNode(0)
    current = dummy

    # Process heap until empty
    while min_heap:
        # Get the smallest node
        val, list_idx, node = heapq.heappop(min_heap)

        # Add to result list
        current.next = node
        current = current.next

        # Add next node from the same list to heap
        if node.next:
            heapq.heappush(min_heap, (node.next.val, list_idx, node.next))

    return dummy.next


def merge_k_sorted_lists_divide_conquer(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Merge K sorted lists using divide and conquer approach.

    Strategy: Pair up lists and merge them, then repeat until one list remains.
    This is like a tournament bracket!

    Time Complexity: O(N log K) where N is total nodes, K is number of lists
    Space Complexity: O(1) if we don't count recursion stack

    Args:
        lists: List of heads of K sorted linked lists

    Returns:
        Head of the merged sorted linked list
    """
    if not lists:
        return None
    if len(lists) == 1:
        return lists[0]

    # Divide and conquer
    while len(lists) > 1:
        merged_lists = []

        # Merge pairs of lists
        for i in range(0, len(lists), 2):
            list1 = lists[i]
            list2 = lists[i + 1] if i + 1 < len(lists) else None
            merged = merge_two_lists(list1, list2)
            merged_lists.append(merged)

        lists = merged_lists

    return lists[0]


def merge_two_lists(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
    """
    Merge two sorted linked lists.

    This is the helper function for divide and conquer approach.

    Args:
        l1: Head of first sorted list
        l2: Head of second sorted list

    Returns:
        Head of merged sorted list
    """
    dummy = ListNode(0)
    current = dummy

    while l1 and l2:
        if l1.val <= l2.val:
            current.next = l1
            l1 = l1.next
        else:
            current.next = l2
            l2 = l2.next
        current = current.next

    # Attach remaining nodes
    current.next = l1 if l1 else l2

    return dummy.next


# Use heap approach as primary solution (equally efficient, more intuitive)
merge_k_sorted_lists = merge_k_sorted_lists_heap


# ============================================================================
# HELPER FUNCTIONS FOR TESTING
# ============================================================================

def create_linked_list(values: List[int]) -> Optional[ListNode]:
    """Create a linked list from a list of values."""
    if not values:
        return None

    head = ListNode(values[0])
    current = head
    for val in values[1:]:
        current.next = ListNode(val)
        current = current.next

    return head


def linked_list_to_list(head: Optional[ListNode]) -> List[int]:
    """Convert a linked list to a Python list."""
    result = []
    current = head
    while current:
        result.append(current.val)
        current = current.next
    return result


def print_list(head: Optional[ListNode], name: str = "List"):
    """Pretty print a linked list."""
    values = linked_list_to_list(head)
    print(f"{name}: {values if values else '(empty)'}")


# ============================================================================
# COMPREHENSIVE TEST SUITE
# ============================================================================

def test_basic_merge():
    """Test merging basic sorted lists."""
    # Create lists: [1,4,5], [1,3,4], [2,6]
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]

    result = merge_k_sorted_lists(lists)
    expected = [1, 1, 2, 3, 4, 4, 5, 6]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Basic merge test passed!")


def test_empty_lists():
    """Test edge cases with empty lists."""
    # All empty
    result = merge_k_sorted_lists([])
    assert result is None

    # Mix of empty and non-empty
    lists = [
        None,
        create_linked_list([1, 2]),
        None,
        create_linked_list([3, 4])
    ]
    result = merge_k_sorted_lists(lists)
    expected = [1, 2, 3, 4]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Empty lists test passed!")


def test_single_list():
    """Test with a single list."""
    lists = [create_linked_list([1, 2, 3, 4, 5])]
    result = merge_k_sorted_lists(lists)
    expected = [1, 2, 3, 4, 5]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Single list test passed!")


def test_two_lists():
    """Test merging two lists (base case)."""
    lists = [
        create_linked_list([1, 3, 5]),
        create_linked_list([2, 4, 6])
    ]
    result = merge_k_sorted_lists(lists)
    expected = [1, 2, 3, 4, 5, 6]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Two lists test passed!")


def test_many_lists():
    """Test with many lists."""
    lists = [
        create_linked_list([1, 10, 20]),
        create_linked_list([2, 11, 21]),
        create_linked_list([3, 12, 22]),
        create_linked_list([4, 13, 23]),
        create_linked_list([5, 14, 24]),
    ]
    result = merge_k_sorted_lists(lists)
    expected = [1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 20, 21, 22, 23, 24]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Many lists test passed!")


def test_different_lengths():
    """Test lists of very different lengths."""
    lists = [
        create_linked_list([1]),
        create_linked_list([2, 3, 4, 5, 6, 7, 8]),
        create_linked_list([9, 10])
    ]
    result = merge_k_sorted_lists(lists)
    expected = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Different lengths test passed!")


def test_duplicate_values():
    """Test with duplicate values across lists."""
    lists = [
        create_linked_list([1, 1, 1]),
        create_linked_list([1, 1, 2]),
        create_linked_list([2, 2, 2])
    ]
    result = merge_k_sorted_lists(lists)
    expected = [1, 1, 1, 1, 1, 2, 2, 2, 2]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Duplicate values test passed!")


def test_negative_numbers():
    """Test with negative numbers."""
    lists = [
        create_linked_list([-5, -3, 0]),
        create_linked_list([-4, -2, 1]),
        create_linked_list([-1, 2, 3])
    ]
    result = merge_k_sorted_lists(lists)
    expected = [-5, -4, -3, -2, -1, 0, 1, 2, 3]
    actual = linked_list_to_list(result)

    assert actual == expected, f"Expected {expected}, got {actual}"
    print("✓ Negative numbers test passed!")


def test_both_approaches():
    """Test that both approaches give same result."""
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]

    # Test heap approach
    lists_copy1 = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result1 = merge_k_sorted_lists_heap(lists_copy1)
    actual1 = linked_list_to_list(result1)

    # Test divide and conquer approach
    lists_copy2 = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result2 = merge_k_sorted_lists_divide_conquer(lists_copy2)
    actual2 = linked_list_to_list(result2)

    assert actual1 == actual2, f"Approaches disagree: {actual1} vs {actual2}"
    expected = [1, 1, 2, 3, 4, 4, 5, 6]
    assert actual1 == expected, f"Expected {expected}, got {actual1}"

    print("✓ Both approaches test passed!")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "=" * 60)
    print("Running Merge K Sorted Lists Test Suite")
    print("=" * 60 + "\n")

    test_basic_merge()
    test_empty_lists()
    test_single_list()
    test_two_lists()
    test_many_lists()
    test_different_lengths()
    test_duplicate_values()
    test_negative_numbers()
    test_both_approaches()

    print("\n" + "=" * 60)
    print("🎉 ALL TESTS PASSED! 🎉")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # Run the test suite
    run_all_tests()

    # Interactive demo
    print("\n" + "=" * 60)
    print("Interactive Demo")
    print("=" * 60 + "\n")

    print("Creating 3 sorted lists:")
    list1 = create_linked_list([1, 4, 5])
    list2 = create_linked_list([1, 3, 4])
    list3 = create_linked_list([2, 6])

    print_list(list1, "List 1")
    print_list(list2, "List 2")
    print_list(list3, "List 3")

    print("\nMerging using heap approach...")
    lists_heap = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result_heap = merge_k_sorted_lists_heap(lists_heap)
    print_list(result_heap, "Result (Heap)")

    print("\nMerging using divide & conquer approach...")
    lists_dc = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result_dc = merge_k_sorted_lists_divide_conquer(lists_dc)
    print_list(result_dc, "Result (Divide & Conquer)")

    print("\nBoth approaches produce the same result! ✨")
