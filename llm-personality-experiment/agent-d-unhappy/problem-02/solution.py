"""
Merge K Sorted Lists
Using min heap for efficient merging
"""

import heapq
from typing import List, Optional


class ListNode:
    """Singly linked list node"""
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __lt__(self, other):
        """For heap comparison"""
        return self.val < other.val


def merge_k_lists(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Merge k sorted linked lists into one sorted list

    Time: O(N log k) where N is total nodes, k is number of lists
    Space: O(k) for the heap
    """
    if not lists:
        return None

    # Min heap to track smallest current element from each list
    heap = []

    # Initialize heap with first node from each list
    for i, node in enumerate(lists):
        if node:
            heapq.heappush(heap, (node.val, i, node))

    dummy = ListNode(0)
    current = dummy
    list_pointers = lists[:]  # Track current position in each list

    while heap:
        val, list_idx, node = heapq.heappop(heap)

        # Add to result
        current.next = node
        current = current.next

        # Add next node from same list if exists
        if node.next:
            heapq.heappush(heap, (node.next.val, list_idx, node.next))

    return dummy.next


def create_linked_list(values: List[int]) -> Optional[ListNode]:
    """Helper to create linked list from array"""
    if not values:
        return None
    head = ListNode(values[0])
    current = head
    for val in values[1:]:
        current.next = ListNode(val)
        current = current.next
    return head


def linked_list_to_array(head: Optional[ListNode]) -> List[int]:
    """Helper to convert linked list to array"""
    result = []
    while head:
        result.append(head.val)
        head = head.next
    return result


def test_merge_k_lists():
    """Test cases for merge k sorted lists"""
    print("Testing Merge K Sorted Lists...")

    # Test 1: Basic case with 3 lists
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result = merge_k_lists(lists)
    assert linked_list_to_array(result) == [1, 1, 2, 3, 4, 4, 5, 6], "Failed: Test 1"
    print("✓ Test 1 passed: Basic merge of 3 lists")

    # Test 2: Empty lists
    result = merge_k_lists([])
    assert result is None, "Failed: Empty input"
    print("✓ Test 2 passed: Empty lists")

    # Test 3: Lists with None
    lists = [None, None, None]
    result = merge_k_lists(lists)
    assert result is None, "Failed: All None lists"
    print("✓ Test 3 passed: All None lists")

    # Test 4: Single list
    lists = [create_linked_list([1, 2, 3, 4, 5])]
    result = merge_k_lists(lists)
    assert linked_list_to_array(result) == [1, 2, 3, 4, 5], "Failed: Single list"
    print("✓ Test 4 passed: Single list")

    # Test 5: Lists of different lengths
    lists = [
        create_linked_list([1]),
        create_linked_list([2, 3, 4, 5, 6]),
        create_linked_list([0]),
        create_linked_list([7, 8])
    ]
    result = merge_k_lists(lists)
    assert linked_list_to_array(result) == [0, 1, 2, 3, 4, 5, 6, 7, 8], "Failed: Different lengths"
    print("✓ Test 5 passed: Different lengths")

    # Test 6: Some empty lists mixed in
    lists = [
        create_linked_list([1, 4, 5]),
        None,
        create_linked_list([2, 6]),
        None,
        create_linked_list([3])
    ]
    result = merge_k_lists(lists)
    assert linked_list_to_array(result) == [1, 2, 3, 4, 5, 6], "Failed: Mixed with None"
    print("✓ Test 6 passed: Mixed with None")

    # Test 7: Large numbers
    lists = [
        create_linked_list(list(range(0, 100, 3))),
        create_linked_list(list(range(1, 100, 3))),
        create_linked_list(list(range(2, 100, 3)))
    ]
    result = merge_k_lists(lists)
    expected = sorted(list(range(0, 100, 3)) + list(range(1, 100, 3)) + list(range(2, 100, 3)))
    assert linked_list_to_array(result) == expected, "Failed: Large lists"
    print("✓ Test 7 passed: Large lists")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_merge_k_lists()
