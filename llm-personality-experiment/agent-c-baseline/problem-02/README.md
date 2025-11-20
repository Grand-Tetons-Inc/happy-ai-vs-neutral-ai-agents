# Problem 2: Merge K Sorted Lists

## Problem Description
Merge K sorted linked lists into one sorted linked list. Optimize for efficiency.

## Approach
Implemented two solutions:

### Solution 1: Min Heap (Primary)
- Use min heap to track smallest element from each list
- Extract minimum, add to result, push next element from same list
- Time: O(N log k) where N = total nodes, k = number of lists
- Space: O(k) for heap

### Solution 2: Divide and Conquer
- Recursively merge pairs of lists
- Reduces problem size by half each iteration
- Time: O(N log k)
- Space: O(log k) for recursion stack

## Key Design Decisions:
1. Min heap approach is more intuitive and efficient for memory
2. Custom __lt__ method on ListNode for heap comparison
3. Dummy node simplifies result list construction

## Time Complexity
- Min Heap: O(N log k)
- Divide and Conquer: O(N log k)

## Space Complexity
- Min Heap: O(k)
- Divide and Conquer: O(log k)

## Test Cases
1. Basic case with 3 sorted lists
2. Empty input
3. Single list
4. Lists with None values
5. Divide and conquer validation

All tests pass successfully.
