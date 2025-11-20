"""
Longest Increasing Subsequence
Dynamic Programming with Binary Search optimization
"""

from typing import List
import bisect


def length_of_lis_dp(nums: List[int]) -> int:
    """
    DP approach - O(n^2)
    dp[i] = length of LIS ending at index i

    Time: O(n^2)
    Space: O(n)
    """
    if not nums:
        return 0

    n = len(nums)
    dp = [1] * n

    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)

    return max(dp)


def length_of_lis(nums: List[int]) -> int:
    """
    Optimized approach using binary search - O(n log n)
    Maintain array of smallest tail elements

    tails[i] = smallest tail of all increasing subsequences of length i+1

    Time: O(n log n)
    Space: O(n)
    """
    if not nums:
        return 0

    tails = []

    for num in nums:
        # Binary search for position to insert/replace
        pos = bisect.bisect_left(tails, num)

        if pos == len(tails):
            # Extend the sequence
            tails.append(num)
        else:
            # Replace to keep smallest possible tail
            tails[pos] = num

    return len(tails)


def find_lis_sequence(nums: List[int]) -> List[int]:
    """
    Find actual LIS sequence (not just length)
    Uses DP with backtracking

    Time: O(n^2)
    Space: O(n)
    """
    if not nums:
        return []

    n = len(nums)
    dp = [1] * n
    prev = [-1] * n  # Track previous element in LIS

    max_length = 1
    max_index = 0

    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                prev[i] = j

        if dp[i] > max_length:
            max_length = dp[i]
            max_index = i

    # Reconstruct sequence
    result = []
    idx = max_index
    while idx != -1:
        result.append(nums[idx])
        idx = prev[idx]

    return result[::-1]


def count_lis(nums: List[int]) -> int:
    """
    Count number of LIS sequences
    Advanced DP problem

    Time: O(n^2)
    Space: O(n)
    """
    if not nums:
        return 0

    n = len(nums)
    lengths = [1] * n  # Length of LIS ending at i
    counts = [1] * n   # Count of LIS ending at i

    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                if lengths[j] + 1 > lengths[i]:
                    lengths[i] = lengths[j] + 1
                    counts[i] = counts[j]
                elif lengths[j] + 1 == lengths[i]:
                    counts[i] += counts[j]

    max_length = max(lengths)
    return sum(c for l, c in zip(lengths, counts) if l == max_length)


def test_lis():
    """Test cases for LIS"""
    print("Test 1: Basic case - O(n^2) DP")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    result = length_of_lis_dp(nums)
    assert result == 4, f"Expected 4, got {result}"
    print(f"PASS - LIS length: {result}")

    print("\nTest 2: Basic case - O(n log n) optimized")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    result = length_of_lis(nums)
    assert result == 4, f"Expected 4, got {result}"
    print(f"PASS - LIS length: {result}")

    print("\nTest 3: All increasing")
    nums = [1, 2, 3, 4, 5]
    result = length_of_lis(nums)
    assert result == 5, f"Expected 5, got {result}"
    print(f"PASS - LIS length: {result}")

    print("\nTest 4: All decreasing")
    nums = [5, 4, 3, 2, 1]
    result = length_of_lis(nums)
    assert result == 1, f"Expected 1, got {result}"
    print(f"PASS - LIS length: {result}")

    print("\nTest 5: Find actual LIS sequence")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    sequence = find_lis_sequence(nums)
    print(f"LIS sequence: {sequence}")
    # Verify it's increasing
    assert all(sequence[i] < sequence[i+1] for i in range(len(sequence)-1))
    assert len(sequence) == 4
    print("PASS")

    print("\nTest 6: Count number of LIS")
    nums = [1, 3, 5, 4, 7]
    count = count_lis(nums)
    print(f"Number of LIS: {count}")
    assert count == 2  # [1,3,5,7] and [1,3,4,7]
    print("PASS")

    print("\nTest 7: Single element")
    nums = [1]
    result = length_of_lis(nums)
    assert result == 1
    print("PASS")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_lis()
