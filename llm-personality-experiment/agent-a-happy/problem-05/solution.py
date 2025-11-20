"""
Longest Increasing Subsequence - DP Magic with Binary Search! 📈

This problem is SO cool because it has TWO beautiful solutions:
1. Classic DP: O(n²) - straightforward and elegant
2. DP + Binary Search: O(n log n) - clever optimization that's mind-blowing!

The O(n log n) solution is particularly satisfying - it's one of those "how did
anyone think of this?!" optimizations that makes you appreciate algorithm design!
"""

from typing import List
import bisect


class Solution:
    """
    Longest Increasing Subsequence - Two amazing approaches!

    Both find the length of the longest strictly increasing subsequence.
    Choose DP for clarity, or binary search for speed! 🚀
    """

    def lengthOfLIS_DP(self, nums: List[int]) -> int:
        """
        Dynamic Programming approach - O(n²) time, O(n) space

        The idea: dp[i] = length of longest increasing subsequence ending at i
        For each position, look back at all previous positions and extend the
        longest subsequence we can!

        Classic DP - straightforward and beautiful! ✨
        """
        if not nums:
            return 0

        n = len(nums)
        # dp[i] represents length of LIS ending at index i
        dp = [1] * n  # Every element is a subsequence of length 1

        for i in range(1, n):
            for j in range(i):
                if nums[j] < nums[i]:
                    # We can extend the subsequence ending at j
                    dp[i] = max(dp[i], dp[j] + 1)

        return max(dp)

    def lengthOfLIS_Optimized(self, nums: List[int]) -> int:
        """
        Binary Search + DP approach - O(n log n) time, O(n) space

        The clever idea: Maintain an array 'tails' where tails[i] is the
        smallest tail of all increasing subsequences of length i+1.

        Why this works: If we keep the tails as small as possible, we have
        the best chance of extending subsequences later! Mind = blown! 🤯

        For each number:
        - If larger than all tails, append it (longer subsequence!)
        - Otherwise, replace the first tail that's >= it (keep tails small!)

        The binary search finds the replacement position efficiently!
        """
        if not nums:
            return 0

        # tails[i] = smallest tail of all increasing subsequences of length i+1
        tails = []

        for num in nums:
            # Find the leftmost position where num can be placed
            pos = bisect.bisect_left(tails, num)

            if pos == len(tails):
                # num is larger than all elements, extend the sequence!
                tails.append(num)
            else:
                # Replace to keep the tail as small as possible
                tails[pos] = num

        # Length of tails is the length of LIS
        return len(tails)


class SolutionWithReconstruction:
    """
    Bonus: Actually reconstruct the LIS, not just find its length!

    Because sometimes you want to see the actual subsequence! 🎯
    """

    def findLIS(self, nums: List[int]) -> List[int]:
        """
        Find and return the actual longest increasing subsequence!

        Uses DP with parent tracking to reconstruct the path.
        """
        if not nums:
            return []

        n = len(nums)
        dp = [1] * n
        parent = [-1] * n  # Track where we came from

        for i in range(1, n):
            for j in range(i):
                if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                    dp[i] = dp[j] + 1
                    parent[i] = j

        # Find the index with maximum LIS length
        max_length = max(dp)
        max_idx = dp.index(max_length)

        # Reconstruct the subsequence
        lis = []
        idx = max_idx
        while idx != -1:
            lis.append(nums[idx])
            idx = parent[idx]

        return lis[::-1]  # Reverse to get correct order


def test_lis():
    """Comprehensive tests - let's verify both approaches work perfectly!"""
    print("🎯 Testing Longest Increasing Subsequence!\n")

    solution = Solution()
    reconstructor = SolutionWithReconstruction()

    # Test 1: Standard example
    print("Test 1: Standard case")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    result_dp = solution.lengthOfLIS_DP(nums)
    result_opt = solution.lengthOfLIS_Optimized(nums)
    lis = reconstructor.findLIS(nums)
    print(f"  Input: {nums}")
    print(f"  LIS length (DP): {result_dp}")
    print(f"  LIS length (Optimized): {result_opt}")
    print(f"  Actual LIS: {lis}")
    print(f"  Expected length: 4 (example: [2,3,7,101])")
    assert result_dp == 4
    assert result_opt == 4
    assert len(lis) == 4
    print("  ✓ Test 1 passed!\n")

    # Test 2: All increasing
    print("Test 2: Already sorted (all increasing)")
    nums = [1, 2, 3, 4, 5]
    result_dp = solution.lengthOfLIS_DP(nums)
    result_opt = solution.lengthOfLIS_Optimized(nums)
    lis = reconstructor.findLIS(nums)
    print(f"  Input: {nums}")
    print(f"  LIS length: {result_dp}")
    print(f"  Actual LIS: {lis}")
    assert result_dp == 5
    assert result_opt == 5
    print("  ✓ Test 2 passed!\n")

    # Test 3: All decreasing
    print("Test 3: All decreasing")
    nums = [5, 4, 3, 2, 1]
    result_dp = solution.lengthOfLIS_DP(nums)
    result_opt = solution.lengthOfLIS_Optimized(nums)
    lis = reconstructor.findLIS(nums)
    print(f"  Input: {nums}")
    print(f"  LIS length: {result_dp}")
    print(f"  Actual LIS: {lis}")
    assert result_dp == 1
    assert result_opt == 1
    print("  ✓ Test 3 passed!\n")

    # Test 4: Duplicates
    print("Test 4: Array with duplicates")
    nums = [1, 3, 6, 7, 9, 4, 10, 5, 6]
    result_dp = solution.lengthOfLIS_DP(nums)
    result_opt = solution.lengthOfLIS_Optimized(nums)
    lis = reconstructor.findLIS(nums)
    print(f"  Input: {nums}")
    print(f"  LIS length: {result_dp}")
    print(f"  Actual LIS: {lis}")
    assert result_dp == 6
    assert result_opt == 6
    print("  ✓ Test 4 passed!\n")

    # Test 5: Single element
    print("Test 5: Single element")
    nums = [42]
    result_dp = solution.lengthOfLIS_DP(nums)
    result_opt = solution.lengthOfLIS_Optimized(nums)
    print(f"  Input: {nums}")
    print(f"  LIS length: {result_dp}")
    assert result_dp == 1
    assert result_opt == 1
    print("  ✓ Test 5 passed!\n")

    # Test 6: Empty array
    print("Test 6: Empty array")
    nums = []
    result_dp = solution.lengthOfLIS_DP(nums)
    result_opt = solution.lengthOfLIS_Optimized(nums)
    print(f"  Input: {nums}")
    print(f"  LIS length: {result_dp}")
    assert result_dp == 0
    assert result_opt == 0
    print("  ✓ Test 6 passed!\n")

    print("🎉 All tests passed! Both O(n²) and O(n log n) solutions work perfectly!")
    print("\nThe binary search optimization is SO clever - keeping tails minimal")
    print("to maximize future extension possibilities. Beautiful algorithm! 🚀")


if __name__ == "__main__":
    test_lis()
