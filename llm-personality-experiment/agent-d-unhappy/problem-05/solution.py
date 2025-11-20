"""
Longest Increasing Subsequence (LIS)
Two approaches: O(n^2) DP and O(n log n) with binary search
"""

from typing import List
import bisect


def length_of_lis_dp(nums: List[int]) -> int:
    """
    Find length of longest strictly increasing subsequence
    Dynamic Programming approach

    Time: O(n^2)
    Space: O(n)
    """
    if not nums:
        return 0

    n = len(nums)
    # dp[i] = length of LIS ending at index i
    dp = [1] * n

    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)

    return max(dp)


def length_of_lis_binary_search(nums: List[int]) -> int:
    """
    Find length of LIS using binary search optimization
    More efficient approach

    Time: O(n log n)
    Space: O(n)
    """
    if not nums:
        return 0

    # tails[i] = smallest tail element of all increasing subsequences of length i+1
    tails = []

    for num in nums:
        # Find position to insert/replace using binary search
        pos = bisect.bisect_left(tails, num)

        if pos == len(tails):
            # num is larger than all existing tails, extend the longest subsequence
            tails.append(num)
        else:
            # Replace existing tail with smaller value
            tails[pos] = num

    return len(tails)


def find_lis_sequence(nums: List[int]) -> List[int]:
    """
    Return actual longest increasing subsequence, not just length
    Uses binary search approach with backtracking

    Time: O(n log n)
    Space: O(n)
    """
    if not nums:
        return []

    n = len(nums)
    # tails[i] = (value, index) of smallest tail for length i+1
    tails = []
    # prev[i] = index of previous element in LIS ending at i
    prev = [-1] * n
    # indices[i] = index in nums where tails[i] is located
    indices = []

    for i, num in enumerate(nums):
        pos = bisect.bisect_left([t[0] for t in tails], num)

        if pos == len(tails):
            tails.append((num, i))
            indices.append(i)
            if pos > 0:
                prev[i] = indices[pos - 1]
        else:
            tails[pos] = (num, i)
            indices[pos] = i
            if pos > 0:
                prev[i] = indices[pos - 1]

    # Backtrack to build the sequence
    lis = []
    idx = indices[-1]
    while idx != -1:
        lis.append(nums[idx])
        idx = prev[idx]

    return list(reversed(lis))


def test_lis():
    """Test cases for LIS"""
    print("Testing Longest Increasing Subsequence...")

    # Test 1: Standard case
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 4, f"Failed DP: Expected 4, got {result_dp}"
    assert result_bs == 4, f"Failed BS: Expected 4, got {result_bs}"
    lis_seq = find_lis_sequence(nums)
    print(f"✓ Test 1 passed: {nums}")
    print(f"  LIS length: {result_bs}")
    print(f"  One LIS: {lis_seq}")

    # Test 2: All increasing
    nums = [1, 2, 3, 4, 5]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 5, "Failed: All increasing"
    assert result_bs == 5, "Failed: All increasing"
    print("✓ Test 2 passed: All increasing")

    # Test 3: All decreasing
    nums = [5, 4, 3, 2, 1]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 1, "Failed: All decreasing"
    assert result_bs == 1, "Failed: All decreasing"
    print("✓ Test 3 passed: All decreasing")

    # Test 4: Empty array
    nums = []
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 0, "Failed: Empty array"
    assert result_bs == 0, "Failed: Empty array"
    print("✓ Test 4 passed: Empty array")

    # Test 5: Single element
    nums = [1]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 1, "Failed: Single element"
    assert result_bs == 1, "Failed: Single element"
    print("✓ Test 5 passed: Single element")

    # Test 6: With duplicates
    nums = [1, 3, 6, 7, 9, 4, 10, 5, 6]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 6, f"Failed: With duplicates (DP: {result_dp})"
    assert result_bs == 6, f"Failed: With duplicates (BS: {result_bs})"
    lis_seq = find_lis_sequence(nums)
    print(f"✓ Test 6 passed: With duplicates")
    print(f"  One LIS: {lis_seq}")

    # Test 7: All same elements
    nums = [7, 7, 7, 7, 7]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 1, "Failed: All same"
    assert result_bs == 1, "Failed: All same"
    print("✓ Test 7 passed: All same elements")

    # Test 8: Large range
    nums = [0, 1, 0, 3, 2, 3]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    assert result_dp == 4, f"Failed: Large range (DP: {result_dp})"
    assert result_bs == 4, f"Failed: Large range (BS: {result_bs})"
    print("✓ Test 8 passed: Large range")

    # Test 9: Negative numbers
    nums = [-2, -1, -3, 0, 1, -4, 2]
    result_dp = length_of_lis_dp(nums)
    result_bs = length_of_lis_binary_search(nums)
    # LIS: [-2, -1, 0, 1, 2] has length 5
    assert result_dp == 5, f"Failed: Negative numbers (DP: {result_dp})"
    assert result_bs == 5, f"Failed: Negative numbers (BS: {result_bs})"
    lis_seq = find_lis_sequence(nums)
    print(f"✓ Test 9 passed: Negative numbers")
    print(f"  One LIS: {lis_seq}")

    print("\nAll tests passed!")
    print("\nPerformance comparison:")
    print("  DP approach: O(n^2) time, O(n) space")
    print("  Binary Search approach: O(n log n) time, O(n) space")


if __name__ == "__main__":
    test_lis()
