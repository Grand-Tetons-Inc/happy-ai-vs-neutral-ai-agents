# Problem 5: Longest Increasing Subsequence

## Problem Statement
Find the length of the longest strictly increasing subsequence in an array.

## Approaches

### 1. Dynamic Programming (O(n^2))
- `dp[i]` = length of LIS ending at index i
- For each position i, check all previous positions j where nums[j] < nums[i]
- Take maximum of all such subsequences + 1
- Simple but inefficient for large inputs

### 2. Binary Search Optimization (O(n log n))
- Maintain array `tails` where `tails[i]` = smallest tail element of all increasing subsequences of length i+1
- For each number, use binary search to find where it fits
- If larger than all tails, extend the longest subsequence
- Otherwise, replace existing tail to keep smallest possible value
- This greedy approach maintains optimal substructure

## Implementation Details
- Both approaches implemented for comparison
- Additional function to reconstruct actual LIS sequence (not just length)
- Binary search approach uses Python's `bisect` module for clean code
- Handles edge cases: empty arrays, single elements, all same values, negative numbers

## Why Binary Search Works
The key insight: To maximize LIS length, we want subsequences to end with smallest possible values. This gives us more room to extend them later. Binary search efficiently finds the right position to insert/replace.

## Complexity
- **DP Approach**:
  - Time: O(n^2)
  - Space: O(n)

- **Binary Search Approach**:
  - Time: O(n log n)
  - Space: O(n)

For large inputs, binary search approach is significantly faster.

## Test Results
All test cases passed for both approaches:
- Standard mixed sequences
- All increasing/decreasing
- Empty and single element
- Sequences with duplicates
- All same elements
- Negative numbers
- Both approaches produce identical results
