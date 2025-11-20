# Problem 2: Merge K Sorted Lists

## Problem Description
Merge K sorted linked lists into one sorted linked list. Optimize for efficiency.

## Approach
Implemented two solutions:

### Solution 1: Min Heap (Priority Queue)
- Maintain min heap of size k containing one node from each list
- Extract minimum node and add to result
- Insert next node from same list into heap
- Continue until all nodes processed

### Solution 2: Divide and Conquer
- Recursively merge pairs of lists
- Similar to merge sort
- Reduces to merging two sorted lists repeatedly

## Algorithm Details

### Heap Approach:
1. Initialize heap with head of each non-empty list
2. While heap not empty:
   - Extract minimum node
   - Add to result list
   - If extracted node has next, add to heap
3. Return merged list

### Divide and Conquer:
1. If single list, return it
2. Divide lists into two halves
3. Recursively merge each half
4. Merge the two results

## Complexity

### Heap Approach:
- Time: O(N log k) where N = total nodes, k = number of lists
- Space: O(k) for heap

### Divide and Conquer:
- Time: O(N log k)
- Space: O(log k) for recursion stack

## Implementation Notes
- Added comparison operator to ListNode for heap operations
- Used counter to ensure unique heap entries
- Both approaches handle edge cases (empty lists, None values)
