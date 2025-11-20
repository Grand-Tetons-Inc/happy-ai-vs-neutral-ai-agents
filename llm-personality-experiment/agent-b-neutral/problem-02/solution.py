"""
Merge K Sorted Lists
Time: O(N log k) where N is total number of nodes and k is number of lists
Space: O(k) for the heap
"""

import heapq
from typing import List, Optional


class ListNode:
    """Linked list node"""
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __lt__(self, other):
        """Comparison for heap operations"""
        return self.val < other.val


def mergeKLists(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Merge k sorted linked lists using min heap.

    Algorithm:
    1. Initialize min heap with head of each list
    2. Repeatedly extract minimum node
    3. Add next node from that list to heap
    4. Continue until heap is empty
    """
    if not lists:
        return None

    # Initialize heap with head of each non-empty list
    heap = []
    for i, node in enumerate(lists):
        if node:
            heapq.heappush(heap, (node.val, i, node))

    dummy = ListNode(0)
    current = dummy
    list_counter = len(lists)  # Counter for unique heap entries

    while heap:
        val, idx, node = heapq.heappop(heap)
        current.next = node
        current = current.next

        if node.next:
            heapq.heappush(heap, (node.next.val, list_counter, node.next))
            list_counter += 1

    return dummy.next


def mergeKListsDivideConquer(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """
    Alternative approach using divide and conquer.
    Time: O(N log k), Space: O(log k) for recursion stack
    """
    if not lists:
        return None
    if len(lists) == 1:
        return lists[0]

    def mergeTwoLists(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        """Merge two sorted lists"""
        dummy = ListNode(0)
        current = dummy

        while l1 and l2:
            if l1.val < l2.val:
                current.next = l1
                l1 = l1.next
            else:
                current.next = l2
                l2 = l2.next
            current = current.next

        current.next = l1 if l1 else l2
        return dummy.next

    def mergeHelper(lists: List[Optional[ListNode]], left: int, right: int) -> Optional[ListNode]:
        """Recursively merge lists using divide and conquer"""
        if left == right:
            return lists[left]
        if left > right:
            return None

        mid = (left + right) // 2
        left_merged = mergeHelper(lists, left, mid)
        right_merged = mergeHelper(lists, mid + 1, right)
        return mergeTwoLists(left_merged, right_merged)

    return mergeHelper(lists, 0, len(lists) - 1)


def array_to_list(arr: List[int]) -> Optional[ListNode]:
    """Helper: Convert array to linked list"""
    if not arr:
        return None
    head = ListNode(arr[0])
    current = head
    for val in arr[1:]:
        current.next = ListNode(val)
        current = current.next
    return head


def list_to_array(head: Optional[ListNode]) -> List[int]:
    """Helper: Convert linked list to array"""
    result = []
    while head:
        result.append(head.val)
        head = head.next
    return result


def test_merge_k_lists():
    """Test cases for merge k sorted lists"""
    print("Test 1: Multiple lists")
    lists = [
        array_to_list([1, 4, 5]),
        array_to_list([1, 3, 4]),
        array_to_list([2, 6])
    ]
    result = mergeKLists(lists)
    assert list_to_array(result) == [1, 1, 2, 3, 4, 4, 5, 6]
    print("✓ Test 1 passed (heap method)")

    print("\nTest 2: Multiple lists (divide and conquer)")
    lists = [
        array_to_list([1, 4, 5]),
        array_to_list([1, 3, 4]),
        array_to_list([2, 6])
    ]
    result = mergeKListsDivideConquer(lists)
    assert list_to_array(result) == [1, 1, 2, 3, 4, 4, 5, 6]
    print("✓ Test 2 passed (divide and conquer method)")

    print("\nTest 3: Empty lists")
    result = mergeKLists([])
    assert list_to_array(result) == []
    print("✓ Test 3 passed")

    print("\nTest 4: Single list")
    lists = [array_to_list([1, 2, 3])]
    result = mergeKLists(lists)
    assert list_to_array(result) == [1, 2, 3]
    print("✓ Test 4 passed")

    print("\nTest 5: Lists with None")
    lists = [array_to_list([1, 2]), None, array_to_list([3, 4])]
    result = mergeKLists(lists)
    assert list_to_array(result) == [1, 2, 3, 4]
    print("✓ Test 5 passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_merge_k_lists()
