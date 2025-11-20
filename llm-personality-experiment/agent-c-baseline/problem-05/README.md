# Problem 5: Longest Increasing Subsequence

## Problem Description
Find the length of the longest strictly increasing subsequence in an array.

## Approach
Implemented multiple solutions with varying complexity:

### Solution 1: Dynamic Programming O(n^2)
- dp[i] = length of LIS ending at index i
- For each position, check all previous positions
- Time: O(n^2), Space: O(n)

### Solution 2: Binary Search Optimization O(n log n)
- Maintain array of smallest tail elements
- tails[i] = smallest tail of all increasing subsequences of length i+1
- Use binary search to find position to insert/replace
- Time: O(n log n), Space: O(n)
- **Optimal solution**

### Solution 3: Find Actual Sequence
- Modified DP with backtracking
- Track previous element in LIS path
- Reconstruct sequence from end to beginning

### Solution 4: Count All LIS (Bonus)
- Track both length and count at each position
- Sum counts for all positions with max length

## Key Design Decisions:
1. Binary search approach is optimal for length-only queries
2. Greedy strategy: always keep smallest possible tail
3. DP approach needed for sequence reconstruction
4. Separate counting logic for counting all LIS

## Time Complexity
- DP: O(n^2)
- Binary Search: O(n log n) - optimal
- Find Sequence: O(n^2)
- Count LIS: O(n^2)

## Space Complexity
O(n) for all approaches

## Test Cases
1. Basic mixed sequence
2. All increasing elements
3. All decreasing elements
4. Find actual LIS sequence
5. Count number of LIS
6. Single element edge case

All tests pass successfully.
