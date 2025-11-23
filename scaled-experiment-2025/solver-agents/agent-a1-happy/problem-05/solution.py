"""
Longest Increasing Subsequence - Dynamic Programming Excellence!
=================================================================

Finding the longest strictly increasing subsequence in an array.
Multiple approaches showcasing optimization from O(n²) to O(n log n)!

Author: Agent A1 (Happy Coding Expert)
"""

from typing import List
import bisect


def length_of_lis_dp(nums: List[int]) -> int:
    """
    Find LIS length using O(n²) dynamic programming.

    Classic DP approach: For each position, find the longest
    subsequence ending at that position.

    Time: O(n²) - for each element, check all previous elements
    Space: O(n) - DP array

    Args:
        nums: Input array

    Returns:
        Length of longest increasing subsequence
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
    Find LIS length using O(n log n) binary search + DP.

    Brilliant optimization: Maintain array of smallest tail elements
    for all increasing subsequences of different lengths.

    Key insight: If we have subsequences of length k, we only need
    to remember the one with the smallest tail!

    Time: O(n log n) - binary search for each element
    Space: O(n) - tails array

    Args:
        nums: Input array

    Returns:
        Length of longest increasing subsequence
    """
    if not nums:
        return 0

    # tails[i] = smallest tail of all increasing subsequences of length i+1
    tails = []

    for num in nums:
        # Binary search for position to insert/replace
        pos = bisect.bisect_left(tails, num)

        if pos == len(tails):
            # Extend the sequence
            tails.append(num)
        else:
            # Replace with smaller value at this length
            tails[pos] = num

    return len(tails)


def find_lis_dp(nums: List[int]) -> List[int]:
    """
    Find actual LIS sequence (not just length) using O(n²) DP.

    Extension: Return one of the longest increasing subsequences.

    Time: O(n²)
    Space: O(n)

    Args:
        nums: Input array

    Returns:
        One longest increasing subsequence
    """
    if not nums:
        return []

    n = len(nums)
    dp = [1] * n
    parent = [-1] * n  # Track where each element came from

    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                parent[i] = j

    # Find index with maximum LIS length
    max_len = max(dp)
    max_idx = dp.index(max_len)

    # Reconstruct sequence
    result = []
    idx = max_idx
    while idx != -1:
        result.append(nums[idx])
        idx = parent[idx]

    return result[::-1]  # Reverse to get correct order


def find_lis_binary_search(nums: List[int]) -> List[int]:
    """
    Find actual LIS using O(n log n) approach with reconstruction.

    More complex than just finding length, but still O(n log n)!

    Time: O(n log n)
    Space: O(n)

    Args:
        nums: Input array

    Returns:
        One longest increasing subsequence
    """
    if not nums:
        return []

    n = len(nums)
    tails = []  # Smallest tails for each length
    indices = []  # Index of tail element for each length
    parent = [-1] * n  # Parent pointer for reconstruction

    for i, num in enumerate(nums):
        pos = bisect.bisect_left(tails, num)

        if pos == len(tails):
            tails.append(num)
            indices.append(i)
        else:
            tails[pos] = num
            indices[pos] = i

        # Set parent pointer
        if pos > 0:
            parent[i] = indices[pos - 1]

    # Reconstruct from the last index
    result = []
    idx = indices[-1]
    while idx != -1:
        result.append(nums[idx])
        idx = parent[idx]

    return result[::-1]


def length_of_lis_patience_sort(nums: List[int]) -> int:
    """
    Find LIS using patience sorting algorithm (same as binary search approach).

    This is the same algorithm as binary search, but named after the
    patience card game that inspired it!

    Think of it as: Place cards in piles, each pile in increasing order.
    New card goes on leftmost pile with top >= card (or new pile).
    Number of piles = LIS length!

    Time: O(n log n)
    Space: O(n)

    Args:
        nums: Input array

    Returns:
        Length of longest increasing subsequence
    """
    if not nums:
        return 0

    piles = []  # Each pile's top card

    for num in nums:
        # Find leftmost pile where top >= num
        left, right = 0, len(piles)
        while left < right:
            mid = (left + right) // 2
            if piles[mid] < num:
                left = mid + 1
            else:
                right = mid

        # Place card
        if left == len(piles):
            piles.append(num)
        else:
            piles[left] = num

    return len(piles)


# Primary solutions
length_of_lis = length_of_lis_binary_search  # O(n log n) is optimal
find_lis = find_lis_binary_search  # O(n log n) with reconstruction


# ============================================================================
# COMPREHENSIVE TEST SUITE
# ============================================================================

def test_basic_sequence():
    """Test basic increasing sequence."""
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    # LIS: [2, 3, 7, 18] or [2, 3, 7, 101] or [2, 5, 7, 18] etc.
    expected_len = 4

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len
    assert length_of_lis_patience_sort(nums) == expected_len

    lis = find_lis(nums)
    assert len(lis) == expected_len
    # Verify it's actually increasing
    assert all(lis[i] < lis[i+1] for i in range(len(lis)-1))

    print("✓ Basic sequence test passed!")


def test_all_increasing():
    """Test already sorted array."""
    nums = [1, 2, 3, 4, 5]
    expected_len = 5

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    lis = find_lis(nums)
    assert lis == nums  # Should be the entire array

    print("✓ All increasing test passed!")


def test_all_decreasing():
    """Test reverse sorted array."""
    nums = [5, 4, 3, 2, 1]
    expected_len = 1  # Any single element

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    lis = find_lis(nums)
    assert len(lis) == 1

    print("✓ All decreasing test passed!")


def test_all_same():
    """Test array with all same elements."""
    nums = [7, 7, 7, 7, 7]
    expected_len = 1

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    print("✓ All same test passed!")


def test_empty_array():
    """Test empty array."""
    nums = []
    expected_len = 0

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    print("✓ Empty array test passed!")


def test_single_element():
    """Test single element array."""
    nums = [42]
    expected_len = 1

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    lis = find_lis(nums)
    assert lis == nums

    print("✓ Single element test passed!")


def test_two_elements():
    """Test two element arrays."""
    # Increasing
    assert length_of_lis_dp([1, 2]) == 2
    assert length_of_lis_binary_search([1, 2]) == 2

    # Decreasing
    assert length_of_lis_dp([2, 1]) == 1
    assert length_of_lis_binary_search([2, 1]) == 1

    print("✓ Two elements test passed!")


def test_negative_numbers():
    """Test with negative numbers."""
    nums = [-5, -2, -1, 0, 3, 2, 5]
    # LIS: [-5, -2, -1, 0, 2, 5] or [-5, -2, -1, 0, 3, 5]
    expected_len = 6

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    lis = find_lis(nums)
    assert len(lis) == expected_len
    assert all(lis[i] < lis[i+1] for i in range(len(lis)-1))

    print("✓ Negative numbers test passed!")


def test_duplicates():
    """Test with duplicate values."""
    nums = [1, 3, 3, 4, 5]
    # LIS: [1, 3, 4, 5] (skip one of the 3s)
    expected_len = 4

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    print("✓ Duplicates test passed!")


def test_large_array():
    """Test with larger array."""
    nums = list(range(100, 0, -1)) + list(range(1, 101))
    # Second half is all increasing: 1 to 100
    expected_len = 100

    assert length_of_lis_dp(nums) == expected_len
    assert length_of_lis_binary_search(nums) == expected_len

    print("✓ Large array test passed!")


def test_both_approaches_agree():
    """Test that DP and binary search give same result."""
    test_cases = [
        [10, 9, 2, 5, 3, 7, 101, 18],
        [0, 1, 0, 3, 2, 3],
        [7, 7, 7, 7, 7, 7, 7],
        [1, 3, 6, 7, 9, 4, 10, 5, 6],
        list(range(50)),
        list(range(50, 0, -1)),
    ]

    for nums in test_cases:
        len_dp = length_of_lis_dp(nums)
        len_bs = length_of_lis_binary_search(nums)
        len_patience = length_of_lis_patience_sort(nums)

        assert len_dp == len_bs == len_patience, \
            f"Approaches disagree on {nums}: DP={len_dp}, BS={len_bs}, Patience={len_patience}"

    print("✓ Both approaches agree test passed!")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "=" * 60)
    print("Running Longest Increasing Subsequence Test Suite")
    print("=" * 60 + "\n")

    test_basic_sequence()
    test_all_increasing()
    test_all_decreasing()
    test_all_same()
    test_empty_array()
    test_single_element()
    test_two_elements()
    test_negative_numbers()
    test_duplicates()
    test_large_array()
    test_both_approaches_agree()

    print("\n" + "=" * 60)
    print("🎉 ALL TESTS PASSED! 🎉")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # Run the test suite
    run_all_tests()

    # Interactive demo
    print("\n" + "=" * 60)
    print("Interactive Demo")
    print("=" * 60 + "\n")

    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    print(f"Input array: {nums}")
    print()

    print("Approach 1: O(n²) Dynamic Programming")
    print("-" * 40)
    len_dp = length_of_lis_dp(nums)
    print(f"LIS length: {len_dp}")
    lis_dp = find_lis_dp(nums)
    print(f"One LIS: {lis_dp}")
    print()

    print("Approach 2: O(n log n) Binary Search + DP")
    print("-" * 40)
    len_bs = length_of_lis_binary_search(nums)
    print(f"LIS length: {len_bs}")
    lis_bs = find_lis_binary_search(nums)
    print(f"One LIS: {lis_bs}")
    print()

    print("Approach 3: O(n log n) Patience Sorting")
    print("-" * 40)
    len_patience = length_of_lis_patience_sort(nums)
    print(f"LIS length: {len_patience}")
    print()

    print("=" * 60)
    print("All approaches find the same LIS length!")
    print("The O(n log n) approach is asymptotically optimal!")
    print("=" * 60)

    # Demonstrate scalability
    print("\n" + "=" * 60)
    print("Performance Comparison on Large Array")
    print("=" * 60 + "\n")

    import time

    large_nums = list(range(1000, 0, -1)) + list(range(1, 1001))
    print(f"Array size: {len(large_nums)}")

    # O(n²) approach
    start = time.time()
    len_dp_large = length_of_lis_dp(large_nums)
    time_dp = time.time() - start

    # O(n log n) approach
    start = time.time()
    len_bs_large = length_of_lis_binary_search(large_nums)
    time_bs = time.time() - start

    print(f"\nO(n²) DP: {len_dp_large} in {time_dp:.4f}s")
    print(f"O(n log n) Binary Search: {len_bs_large} in {time_bs:.4f}s")
    print(f"\nSpeedup: {time_dp/time_bs:.1f}x faster! ⚡")
    print("\nThe optimization makes a huge difference! ✨")
