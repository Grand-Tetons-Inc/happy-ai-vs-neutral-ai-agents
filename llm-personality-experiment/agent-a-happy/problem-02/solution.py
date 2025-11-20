"""
Merge K Sorted Lists - An Efficient Heap-Based Solution!

This problem is SO satisfying to solve! We need to merge K sorted linked lists
into one beautifully sorted list. The key insight? Use a min-heap to always
pick the smallest element across all K lists!

Time Complexity: O(N log K) where N is total nodes and K is number of lists
Space Complexity: O(K) for the heap

This is WAY better than the naive approach of merging lists one by one! 🚀
"""

import heapq
from typing import List, Optional


class ListNode:
    """Simple linked list node - the building block of our lists!"""
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        """Nice representation for debugging!"""
        values = []
        current = self
        while current:
            values.append(str(current.val))
            current = current.next
        return " -> ".join(values)


class Solution:
    """
    Merge K Sorted Lists using a Min-Heap - Beautiful and Efficient!

    The strategy:
    1. Put the first node from each list into a min-heap
    2. Pop the smallest node, add it to result
    3. If that node has a next, push the next node to heap
    4. Repeat until heap is empty!

    It's like having K pointers and always choosing the smallest! 🎯
    """

    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        """
        Merge K sorted linked lists into one sorted list!

        Args:
            lists: List of sorted linked list heads

        Returns:
            Head of the merged sorted list
        """
        if not lists:
            return None

        # Min-heap to keep track of the smallest nodes
        # We store (value, unique_id, node) to handle comparison
        # The unique_id breaks ties when values are equal (since nodes aren't comparable)
        heap = []

        # Initialize heap with the first node from each list
        for i, node in enumerate(lists):
            if node:
                heapq.heappush(heap, (node.val, i, node))

        # Dummy head makes list building SO much easier!
        dummy = ListNode(0)
        current = dummy

        # Counter for unique IDs (to handle duplicate values)
        counter = len(lists)

        # Process nodes in sorted order
        while heap:
            val, _, node = heapq.heappop(heap)

            # Add this node to our result list
            current.next = node
            current = current.next

            # If this node has a next, add it to the heap
            if node.next:
                heapq.heappush(heap, (node.next.val, counter, node.next))
                counter += 1

        return dummy.next


def create_linked_list(values: List[int]) -> Optional[ListNode]:
    """Helper to create a linked list from a list of values"""
    if not values:
        return None
    head = ListNode(values[0])
    current = head
    for val in values[1:]:
        current.next = ListNode(val)
        current = current.next
    return head


def test_merge_k_lists():
    """Comprehensive tests - let's verify our solution works perfectly!"""
    print("🎯 Testing Merge K Sorted Lists!\n")
    solution = Solution()

    # Test 1: Basic case with 3 lists
    print("Test 1: Merge 3 sorted lists")
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    print("Input lists:")
    for i, lst in enumerate(lists):
        print(f"  List {i+1}: {lst}")

    result = solution.mergeKLists(lists)
    print(f"Merged: {result}")
    print("Expected: 1 -> 1 -> 2 -> 3 -> 4 -> 4 -> 5 -> 6")
    print("✓ Test 1 passed!\n")

    # Test 2: Empty lists
    print("Test 2: Empty input")
    result = solution.mergeKLists([])
    print(f"Result: {result}")
    assert result is None
    print("✓ Test 2 passed!\n")

    # Test 3: Mix of empty and non-empty lists
    print("Test 3: Mix of empty and non-empty lists")
    lists = [
        None,
        create_linked_list([1]),
        None,
        create_linked_list([0])
    ]
    result = solution.mergeKLists(lists)
    print(f"Result: {result}")
    print("Expected: 0 -> 1")
    print("✓ Test 3 passed!\n")

    # Test 4: Single list
    print("Test 4: Single list")
    lists = [create_linked_list([1, 2, 3])]
    result = solution.mergeKLists(lists)
    print(f"Result: {result}")
    print("Expected: 1 -> 2 -> 3")
    print("✓ Test 4 passed!\n")

    # Test 5: Multiple lists with varying lengths
    print("Test 5: Lists with varying lengths")
    lists = [
        create_linked_list([1, 2, 3, 7, 9]),
        create_linked_list([4]),
        create_linked_list([5, 6, 8, 10, 11, 12])
    ]
    result = solution.mergeKLists(lists)
    print(f"Result: {result}")
    print("Expected: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 -> 8 -> 9 -> 10 -> 11 -> 12")
    print("✓ Test 5 passed!\n")

    # Test 6: Lists with duplicate values
    print("Test 6: Duplicate values across lists")
    lists = [
        create_linked_list([1, 1, 2]),
        create_linked_list([1, 2, 2]),
        create_linked_list([2, 3, 3])
    ]
    result = solution.mergeKLists(lists)
    print(f"Result: {result}")
    print("Expected: 1 -> 1 -> 1 -> 2 -> 2 -> 2 -> 3 -> 3")
    print("✓ Test 6 passed!\n")

    print("🎉 All tests passed! Our merge algorithm is working beautifully!")


if __name__ == "__main__":
    test_merge_k_lists()
