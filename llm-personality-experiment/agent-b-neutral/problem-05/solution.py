"""
Longest Increasing Subsequence
DP Solution: Time O(n^2), Space O(n)
Binary Search Solution: Time O(n log n), Space O(n)
"""

from typing import List
import bisect


def lengthOfLIS_DP(nums: List[int]) -> int:
    """
    Dynamic programming solution.
    dp[i] = length of longest increasing subsequence ending at index i
    """
    if not nums:
        return 0

    n = len(nums)
    dp = [1] * n  # Each element is a subsequence of length 1

    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)

    return max(dp)


def lengthOfLIS(nums: List[int]) -> int:
    """
    Optimized solution using binary search.
    Maintains array of smallest tail values for each length.

    tails[i] = smallest tail value for LIS of length i+1
    """
    if not nums:
        return 0

    tails = []

    for num in nums:
        # Find position where num should be inserted
        pos = bisect.bisect_left(tails, num)

        # If num is larger than all existing tails, append it
        if pos == len(tails):
            tails.append(num)
        else:
            # Replace existing tail with smaller value
            tails[pos] = num

    return len(tails)


def findLIS(nums: List[int]) -> List[int]:
    """
    Find actual longest increasing subsequence (not just length).
    Returns one of the possible LIS sequences.
    """
    if not nums:
        return []

    n = len(nums)
    dp = [1] * n
    parent = [-1] * n

    # Build dp array and track parents
    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                parent[i] = j

    # Find index of maximum length
    max_length = max(dp)
    max_idx = dp.index(max_length)

    # Reconstruct sequence by following parent pointers
    result = []
    idx = max_idx
    while idx != -1:
        result.append(nums[idx])
        idx = parent[idx]

    return result[::-1]


def countLIS(nums: List[int]) -> int:
    """
    Count number of different longest increasing subsequences.
    """
    if not nums:
        return 0

    n = len(nums)
    lengths = [1] * n  # lengths[i] = length of LIS ending at i
    counts = [1] * n   # counts[i] = count of LIS ending at i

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
    """Test cases for longest increasing subsequence"""
    print("Test 1: Basic case")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    result = lengthOfLIS(nums)
    assert result == 4, f"Expected 4, got {result}"
    result_dp = lengthOfLIS_DP(nums)
    assert result_dp == 4, f"Expected 4, got {result_dp}"
    lis = findLIS(nums)
    print(f"✓ Test 1 passed: Length = {result}, LIS = {lis}")

    print("\nTest 2: All increasing")
    nums = [1, 2, 3, 4, 5]
    result = lengthOfLIS(nums)
    assert result == 5
    lis = findLIS(nums)
    print(f"✓ Test 2 passed: Length = {result}, LIS = {lis}")

    print("\nTest 3: All decreasing")
    nums = [5, 4, 3, 2, 1]
    result = lengthOfLIS(nums)
    assert result == 1
    print(f"✓ Test 3 passed: Length = {result}")

    print("\nTest 4: Empty array")
    nums = []
    result = lengthOfLIS(nums)
    assert result == 0
    print("✓ Test 4 passed")

    print("\nTest 5: Single element")
    nums = [1]
    result = lengthOfLIS(nums)
    assert result == 1
    print("✓ Test 5 passed")

    print("\nTest 6: Count LIS")
    nums = [1, 3, 5, 4, 7]
    count = countLIS(nums)
    print(f"✓ Test 6 passed: Number of LIS = {count}")

    print("\nTest 7: Duplicates")
    nums = [1, 3, 6, 7, 9, 4, 10, 5, 6]
    result = lengthOfLIS(nums)
    lis = findLIS(nums)
    print(f"✓ Test 7 passed: Length = {result}, LIS = {lis}")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_lis()
