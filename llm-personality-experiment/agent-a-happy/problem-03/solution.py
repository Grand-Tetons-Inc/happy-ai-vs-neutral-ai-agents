"""
Word Ladder - A BFS Graph Adventure! 🎯

This is such a cool problem! We're finding the shortest transformation from one word
to another, changing only one letter at a time, where each intermediate word must
exist in the dictionary.

The key insight? This is a GRAPH problem! Each word is a node, and there's an edge
between words that differ by exactly one letter. BFS gives us the shortest path!

Time Complexity: O(M² × N) where M is word length, N is dictionary size
Space Complexity: O(N) for the queue and visited set
"""

from collections import deque
from typing import List, Set


class Solution:
    """
    Word Ladder Solver using BFS - Finding the shortest path through word space!

    Why BFS? Because it explores paths level by level, guaranteeing we find
    the SHORTEST transformation sequence! How cool is that? 🚀
    """

    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        """
        Find the shortest transformation sequence from beginWord to endWord.

        Args:
            beginWord: Starting word
            endWord: Target word
            wordList: Dictionary of valid words

        Returns:
            Length of shortest transformation sequence, or 0 if impossible
        """
        # Quick check: if endWord isn't in dictionary, it's impossible!
        word_set = set(wordList)
        if endWord not in word_set:
            return 0

        # BFS queue: stores (current_word, transformation_length)
        queue = deque([(beginWord, 1)])
        visited = {beginWord}

        while queue:
            current_word, length = queue.popleft()

            # Found the target! Return the length!
            if current_word == endWord:
                return length

            # Try all possible one-letter transformations
            for next_word in self._get_neighbors(current_word, word_set):
                if next_word not in visited:
                    visited.add(next_word)
                    queue.append((next_word, length + 1))

        # No path found :(
        return 0

    def _get_neighbors(self, word: str, word_set: Set[str]) -> List[str]:
        """
        Find all valid words that differ by exactly one letter.

        This is the magic function that generates our graph edges!
        """
        neighbors = []
        word_chars = list(word)

        for i in range(len(word)):
            original_char = word_chars[i]

            # Try all 26 letters at this position
            for c in 'abcdefghijklmnopqrstuvwxyz':
                if c == original_char:
                    continue

                word_chars[i] = c
                candidate = ''.join(word_chars)

                if candidate in word_set:
                    neighbors.append(candidate)

            # Restore original character
            word_chars[i] = original_char

        return neighbors


class SolutionOptimized:
    """
    Optimized version using bidirectional BFS - Even faster! ⚡

    The idea: Search from both ends simultaneously! When the two search
    frontiers meet, we've found the shortest path!
    """

    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        """Bidirectional BFS for extra speed!"""
        word_set = set(wordList)
        if endWord not in word_set:
            return 0

        # Two sets representing the search frontiers
        begin_set = {beginWord}
        end_set = {endWord}
        visited = set()
        length = 1

        while begin_set and end_set:
            # Always expand the smaller frontier (optimization!)
            if len(begin_set) > len(end_set):
                begin_set, end_set = end_set, begin_set

            # Next level of search
            next_level = set()

            for word in begin_set:
                word_chars = list(word)

                for i in range(len(word)):
                    original_char = word_chars[i]

                    for c in 'abcdefghijklmnopqrstuvwxyz':
                        word_chars[i] = c
                        candidate = ''.join(word_chars)

                        # Found the connection between two frontiers!
                        if candidate in end_set:
                            return length + 1

                        if candidate in word_set and candidate not in visited:
                            visited.add(candidate)
                            next_level.add(candidate)

                    word_chars[i] = original_char

            begin_set = next_level
            length += 1

        return 0


def test_word_ladder():
    """Comprehensive tests - let's explore the word transformation space!"""
    print("🎯 Testing Word Ladder Implementation!\n")

    solution = Solution()
    solution_opt = SolutionOptimized()

    # Test 1: Classic example
    print("Test 1: Classic transformation")
    beginWord = "hit"
    endWord = "cog"
    wordList = ["hot", "dot", "dog", "lot", "log", "cog"]
    result = solution.ladderLength(beginWord, endWord, wordList)
    result_opt = solution_opt.ladderLength(beginWord, endWord, wordList)
    print(f"  Transform '{beginWord}' → '{endWord}'")
    print(f"  Dictionary: {wordList}")
    print(f"  Result (BFS): {result}")
    print(f"  Result (Bidirectional): {result_opt}")
    print(f"  Expected: 5 (hit → hot → dot → dog → cog)")
    assert result == 5
    assert result_opt == 5
    print("  ✓ Test 1 passed!\n")

    # Test 2: No transformation possible
    print("Test 2: Impossible transformation")
    beginWord = "hit"
    endWord = "cog"
    wordList = ["hot", "dot", "dog", "lot", "log"]  # No "cog"!
    result = solution.ladderLength(beginWord, endWord, wordList)
    result_opt = solution_opt.ladderLength(beginWord, endWord, wordList)
    print(f"  Transform '{beginWord}' → '{endWord}'")
    print(f"  Result: {result}")
    print(f"  Expected: 0 (impossible)")
    assert result == 0
    assert result_opt == 0
    print("  ✓ Test 2 passed!\n")

    # Test 3: Direct transformation
    print("Test 3: Direct one-step transformation")
    beginWord = "hot"
    endWord = "dot"
    wordList = ["hot", "dot", "dog"]
    result = solution.ladderLength(beginWord, endWord, wordList)
    result_opt = solution_opt.ladderLength(beginWord, endWord, wordList)
    print(f"  Transform '{beginWord}' → '{endWord}'")
    print(f"  Result: {result}")
    print(f"  Expected: 2 (hot → dot)")
    assert result == 2
    assert result_opt == 2
    print("  ✓ Test 3 passed!\n")

    # Test 4: Longer transformation
    print("Test 4: Longer transformation sequence")
    beginWord = "a"
    endWord = "c"
    wordList = ["a", "b", "c"]
    result = solution.ladderLength(beginWord, endWord, wordList)
    result_opt = solution_opt.ladderLength(beginWord, endWord, wordList)
    print(f"  Transform '{beginWord}' → '{endWord}'")
    print(f"  Result: {result}")
    print(f"  Expected: 2 (a → c)")
    assert result == 2
    assert result_opt == 2
    print("  ✓ Test 4 passed!\n")

    print("🎉 All tests passed! Both BFS implementations work beautifully!")
    print("\nThe bidirectional BFS is particularly elegant - searching from both")
    print("ends simultaneously makes it faster for longer paths! 🚀")


if __name__ == "__main__":
    test_word_ladder()
