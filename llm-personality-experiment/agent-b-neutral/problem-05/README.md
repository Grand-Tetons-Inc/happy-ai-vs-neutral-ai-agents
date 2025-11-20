# Problem 5: Longest Increasing Subsequence

## Problem Description
Find the length of the longest strictly increasing subsequence in an array.

## Approach
Implemented multiple solutions:

### Solution 1: Dynamic Programming O(n^2)
- dp[i] = length of LIS ending at index i
- For each position, check all previous positions
- Update dp[i] based on valid extensions

### Solution 2: Binary Search O(n log n)
- Maintain array of smallest tail values for each length
- For each number, find position using binary search
- Replace or append based on position

### Solution 3: Find Actual Subsequence
- Use DP with parent tracking
- Reconstruct sequence by following parent pointers

### Solution 4: Count Number of LIS
- Track both length and count at each position
- Combine counts when multiple paths exist

## Algorithm Details

### Binary Search Approach:
1. Maintain tails array
2. For each number:
   - Binary search for insertion position
   - If larger than all tails, append
   - Otherwise, replace existing tail
3. Length of tails is answer

## Complexity

### DP Solution:
- Time: O(n^2)
- Space: O(n)

### Binary Search Solution:
- Time: O(n log n)
- Space: O(n)

## Implementation Notes
- Binary search optimizes from O(n^2) to O(n log n)
- Used bisect_left for efficient insertion point finding
- Parent tracking enables sequence reconstruction
- Handles edge cases: empty array, single element, all increasing/decreasing
