"""
Merge K Sorted Lists
Uses min heap for efficient merging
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


def merge_k_sorted_lists(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Merge K sorted linked lists using min heap
    Time: O(N log k) where N is total nodes, k is number of lists
    Space: O(k) for the heap
    """
    if not lists:
        return None

    # Initialize heap with first node from each list
    heap = []
    for i, head in enumerate(lists):
        if head:
            heapq.heappush(heap, (head.val, i, head))

    dummy = ListNode(0)
    current = dummy

    while heap:
        val, i, node = heapq.heappop(heap)
        current.next = node
        current = current.next

        # Add next node from the same list
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))

    return dummy.next


def merge_k_sorted_lists_divide_conquer(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Alternative approach using divide and conquer
    Time: O(N log k)
    Space: O(log k) for recursion stack
    """
    if not lists:
        return None
    if len(lists) == 1:
        return lists[0]

    def merge_two_lists(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        """Merge two sorted lists"""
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

        current.next = l1 if l1 else l2
        return dummy.next

    # Divide and conquer
    while len(lists) > 1:
        merged_lists = []
        for i in range(0, len(lists), 2):
            l1 = lists[i]
            l2 = lists[i + 1] if i + 1 < len(lists) else None
            merged_lists.append(merge_two_lists(l1, l2))
        lists = merged_lists

    return lists[0]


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
    current = head
    while current:
        result.append(current.val)
        current = current.next
    return result


def test_merge_k_sorted_lists():
    """Test cases for merge K sorted lists"""
    print("Test 1: Basic case with 3 lists")
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result = merge_k_sorted_lists(lists)
    assert linked_list_to_array(result) == [1, 1, 2, 3, 4, 4, 5, 6]
    print("PASS")

    print("\nTest 2: Empty lists")
    lists = []
    result = merge_k_sorted_lists(lists)
    assert result is None
    print("PASS")

    print("\nTest 3: Single list")
    lists = [create_linked_list([1, 2, 3])]
    result = merge_k_sorted_lists(lists)
    assert linked_list_to_array(result) == [1, 2, 3]
    print("PASS")

    print("\nTest 4: Lists with None values")
    lists = [create_linked_list([1, 2]), None, create_linked_list([3, 4])]
    result = merge_k_sorted_lists(lists)
    assert linked_list_to_array(result) == [1, 2, 3, 4]
    print("PASS")

    print("\nTest 5: Divide and conquer approach")
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    result = merge_k_sorted_lists_divide_conquer(lists)
    assert linked_list_to_array(result) == [1, 1, 2, 3, 4, 4, 5, 6]
    print("PASS")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_merge_k_sorted_lists()
