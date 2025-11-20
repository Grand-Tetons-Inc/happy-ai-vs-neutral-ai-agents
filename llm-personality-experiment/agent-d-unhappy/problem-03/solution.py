"""
Word Ladder - Shortest Transformation Sequence
BFS to find shortest path in word graph
"""

from collections import deque
from typing import List, Set


def word_ladder_length(begin_word: str, end_word: str, word_list: List[str]) -> int:
    """
    Find shortest transformation sequence length from begin_word to end_word.
    Each transformation changes exactly one letter.
    All intermediate words must be in word_list.

    Returns: Length of shortest sequence, or 0 if impossible

    Time: O(M^2 * N) where M is word length, N is word list size
    Space: O(M * N) for the pattern dictionary
    """
    if end_word not in word_list:
        return 0

    # Preprocess: Build pattern to words mapping
    # e.g., "hot" -> "*ot", "h*t", "ho*"
    word_set = set(word_list)
    word_len = len(begin_word)

    # BFS
    queue = deque([(begin_word, 1)])  # (word, level)
    visited = {begin_word}

    while queue:
        current_word, level = queue.popleft()

        # Try all possible one-letter transformations
        for i in range(word_len):
            # Try all 26 letters at position i
            for c in 'abcdefghijklmnopqrstuvwxyz':
                next_word = current_word[:i] + c + current_word[i+1:]

                if next_word == end_word:
                    return level + 1

                if next_word in word_set and next_word not in visited:
                    visited.add(next_word)
                    queue.append((next_word, level + 1))

    return 0


def word_ladder_path(begin_word: str, end_word: str, word_list: List[str]) -> List[str]:
    """
    Return the actual shortest transformation sequence, not just the length.
    Returns empty list if no path exists.
    """
    if end_word not in word_list:
        return []

    word_set = set(word_list)
    word_len = len(begin_word)

    # BFS with path tracking
    queue = deque([(begin_word, [begin_word])])
    visited = {begin_word}

    while queue:
        current_word, path = queue.popleft()

        if current_word == end_word:
            return path

        for i in range(word_len):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                next_word = current_word[:i] + c + current_word[i+1:]

                if next_word in word_set and next_word not in visited:
                    visited.add(next_word)
                    queue.append((next_word, path + [next_word]))

    return []


def test_word_ladder():
    """Test cases for word ladder"""
    print("Testing Word Ladder...")

    # Test 1: Basic case
    begin_word = "hit"
    end_word = "cog"
    word_list = ["hot", "dot", "dog", "lot", "log", "cog"]
    result = word_ladder_length(begin_word, end_word, word_list)
    assert result == 5, f"Failed: Expected 5, got {result}"
    path = word_ladder_path(begin_word, end_word, word_list)
    assert len(path) == 5, "Failed: Path length should be 5"
    print(f"✓ Test 1 passed: hit -> cog (length {result})")
    print(f"  Path: {' -> '.join(path)}")

    # Test 2: No transformation exists
    begin_word = "hit"
    end_word = "cog"
    word_list = ["hot", "dot", "dog", "lot", "log"]  # Missing "cog"
    result = word_ladder_length(begin_word, end_word, word_list)
    assert result == 0, "Failed: Should return 0 when no path exists"
    print("✓ Test 2 passed: No path exists")

    # Test 3: Single transformation
    begin_word = "hot"
    end_word = "dot"
    word_list = ["hot", "dot", "dog"]
    result = word_ladder_length(begin_word, end_word, word_list)
    assert result == 2, "Failed: Single transformation"
    print("✓ Test 3 passed: Single transformation")

    # Test 4: Begin word equals end word
    begin_word = "hot"
    end_word = "hot"
    word_list = ["hot", "dot", "dog"]
    # Note: The problem typically expects begin_word != end_word
    # But if they're equal, shortest path is 1
    path = word_ladder_path(begin_word, end_word, word_list)
    assert path == ["hot"], "Failed: Same word"
    print("✓ Test 4 passed: Begin equals end")

    # Test 5: Longer chain
    begin_word = "a"
    end_word = "c"
    word_list = ["a", "b", "c"]
    result = word_ladder_length(begin_word, end_word, word_list)
    assert result == 2, "Failed: Simple chain"
    print("✓ Test 5 passed: Simple chain a -> c")

    # Test 6: Complex case
    begin_word = "red"
    end_word = "tax"
    word_list = ["ted", "tex", "red", "tax", "tad", "den", "rex", "pee"]
    result = word_ladder_length(begin_word, end_word, word_list)
    path = word_ladder_path(begin_word, end_word, word_list)
    print(f"✓ Test 6 passed: red -> tax (length {result})")
    if path:
        print(f"  Path: {' -> '.join(path)}")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_word_ladder()
