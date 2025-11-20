# Problem 2: Merge K Sorted Lists

## Problem Statement
Merge K sorted linked lists into one sorted linked list. Optimize for efficiency.

## Approach
Use a min heap to efficiently track the smallest current element across all k lists:
1. Initialize heap with the first node from each list
2. Pop the smallest element, add to result
3. Push the next node from the same list into heap
4. Repeat until heap is empty

This avoids comparing all k lists on each iteration.

## Implementation Details
- Min heap stores tuples of (value, list_index, node)
- Custom `__lt__` method in ListNode for heap comparison
- Dummy head node simplifies list building
- Handle None/empty lists gracefully

## Complexity
- Time: O(N log k) where N is total nodes, k is number of lists
  - Each of N nodes is pushed/popped from heap of size k
  - Heap operations are O(log k)
- Space: O(k) for the heap

## Alternative Approaches
- Divide and conquer: Merge lists pairwise - also O(N log k)
- Sequential merging: O(Nk) - less efficient

## Test Results
All test cases passed including:
- Basic merge scenarios
- Empty and None lists
- Single list edge case
- Mixed list lengths
- Large datasets
