"""
Word Ladder - BFS on an Implicit Graph!
========================================

Finding the shortest transformation sequence from one word to another,
changing one letter at a time. This is BFS in disguise!

Author: Agent A1 (Happy Coding Expert)
"""

from collections import deque, defaultdict
from typing import List, Set


def word_ladder_bfs(begin_word: str, end_word: str, word_list: List[str]) -> int:
    """
    Find shortest transformation sequence length using standard BFS.

    This treats the problem as finding shortest path in an unweighted graph where:
    - Each word is a node
    - Edges connect words that differ by exactly one letter

    Time Complexity: O(M^2 * N) where M = word length, N = word list size
    Space Complexity: O(M * N) for the pattern dictionary

    Args:
        begin_word: Starting word
        end_word: Target word
        word_list: Dictionary of valid words

    Returns:
        Length of shortest transformation sequence, or 0 if impossible
    """
    if end_word not in word_list:
        return 0

    if begin_word == end_word:
        return 1

    # Convert to set for O(1) lookup
    word_set = set(word_list)
    word_set.add(begin_word)

    # Build pattern dictionary for efficient neighbor finding
    # Pattern: "hit" -> ["*it", "h*t", "hi*"]
    pattern_dict = defaultdict(list)
    for word in word_set:
        for i in range(len(word)):
            pattern = word[:i] + '*' + word[i+1:]
            pattern_dict[pattern].append(word)

    # BFS
    queue = deque([(begin_word, 1)])  # (word, length)
    visited = {begin_word}

    while queue:
        current_word, length = queue.popleft()

        # Try all possible one-letter changes
        for i in range(len(current_word)):
            pattern = current_word[:i] + '*' + current_word[i+1:]

            for neighbor in pattern_dict[pattern]:
                if neighbor == end_word:
                    return length + 1

                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, length + 1))

    return 0  # No transformation sequence found


def word_ladder_bidirectional(begin_word: str, end_word: str, word_list: List[str]) -> int:
    """
    Find shortest transformation using bidirectional BFS (optimized).

    Search from both begin_word and end_word simultaneously. When the two
    searches meet, we've found the shortest path!

    This is faster because we're exploring O(b^(d/2)) instead of O(b^d) nodes
    where b is branching factor and d is depth.

    Time Complexity: O(M^2 * N) but typically much faster in practice
    Space Complexity: O(M * N)

    Args:
        begin_word: Starting word
        end_word: Target word
        word_list: Dictionary of valid words

    Returns:
        Length of shortest transformation sequence, or 0 if impossible
    """
    if end_word not in word_list:
        return 0

    if begin_word == end_word:
        return 1

    # Build pattern dictionary
    word_set = set(word_list)
    word_set.add(begin_word)

    pattern_dict = defaultdict(list)
    for word in word_set:
        for i in range(len(word)):
            pattern = word[:i] + '*' + word[i+1:]
            pattern_dict[pattern].append(word)

    # Two sets for bidirectional search
    begin_set = {begin_word}
    end_set = {end_word}
    visited = set()
    length = 1

    # Always expand the smaller set for efficiency
    while begin_set and end_set:
        # Expand the smaller frontier
        if len(begin_set) > len(end_set):
            begin_set, end_set = end_set, begin_set

        # Next level
        next_set = set()

        for word in begin_set:
            if word in visited:
                continue
            visited.add(word)

            # Check all neighbors
            for i in range(len(word)):
                pattern = word[:i] + '*' + word[i+1:]

                for neighbor in pattern_dict[pattern]:
                    if neighbor in end_set:
                        return length + 1

                    if neighbor not in visited:
                        next_set.add(neighbor)

        begin_set = next_set
        length += 1

    return 0


def word_ladder_with_path(begin_word: str, end_word: str, word_list: List[str]) -> List[List[str]]:
    """
    Find ALL shortest transformation sequences (return the actual paths).

    This is an extension that returns the actual transformation sequences,
    not just the length. Useful for understanding the transformations!

    Args:
        begin_word: Starting word
        end_word: Target word
        word_list: Dictionary of valid words

    Returns:
        List of all shortest transformation sequences
    """
    if end_word not in word_list:
        return []

    word_set = set(word_list)
    word_set.add(begin_word)

    # Build pattern dictionary
    pattern_dict = defaultdict(list)
    for word in word_set:
        for i in range(len(word)):
            pattern = word[:i] + '*' + word[i+1:]
            pattern_dict[pattern].append(word)

    # BFS with path tracking
    queue = deque([[begin_word]])
    visited = {begin_word}
    result = []
    found = False

    while queue and not found:
        # Process entire level
        level_size = len(queue)
        level_visited = set()

        for _ in range(level_size):
            path = queue.popleft()
            current_word = path[-1]

            # Try all neighbors
            for i in range(len(current_word)):
                pattern = current_word[:i] + '*' + current_word[i+1:]

                for neighbor in pattern_dict[pattern]:
                    if neighbor == end_word:
                        result.append(path + [neighbor])
                        found = True

                    if neighbor not in visited:
                        queue.append(path + [neighbor])
                        level_visited.add(neighbor)

        # Mark level as visited after processing entire level
        visited.update(level_visited)

    return result


# Primary solution (bidirectional is faster)
word_ladder = word_ladder_bidirectional


# ============================================================================
# COMPREHENSIVE TEST SUITE
# ============================================================================

def test_basic_transformation():
    """Test basic word ladder."""
    begin = "hit"
    end = "cog"
    words = ["hot", "dot", "dog", "lot", "log", "cog"]

    result = word_ladder(begin, end, words)
    expected = 5  # hit -> hot -> dot -> dog -> cog

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ Basic transformation test passed!")


def test_no_transformation():
    """Test when no transformation is possible."""
    begin = "hit"
    end = "cog"
    words = ["hot", "dot", "dog", "lot", "log"]  # Missing "cog"

    result = word_ladder(begin, end, words)
    expected = 0

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ No transformation test passed!")


def test_single_step():
    """Test transformation with single step."""
    begin = "hot"
    end = "dot"
    words = ["hot", "dot"]

    result = word_ladder(begin, end, words)
    expected = 2  # hot -> dot

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ Single step test passed!")


def test_already_at_target():
    """Test when begin and end are the same."""
    begin = "hit"
    end = "hit"
    words = ["hit"]

    # Sequence is just [begin], so length is 1
    result = word_ladder(begin, end, words)
    expected = 1

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ Already at target test passed!")


def test_longer_sequence():
    """Test longer transformation sequence."""
    begin = "a"
    end = "c"
    words = ["a", "b", "c"]

    result = word_ladder(begin, end, words)
    expected = 2  # a -> c (direct, 1 letter difference)

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ Longer sequence test passed!")


def test_multiple_paths():
    """Test when multiple paths exist (should return shortest)."""
    begin = "red"
    end = "tax"
    words = ["ted", "tex", "red", "tax", "tad", "den", "rex", "pee"]

    result = word_ladder(begin, end, words)
    # Possible paths:
    # red -> ted -> tex -> tax (length 4)
    # red -> ted -> tad -> tax (length 4)
    # red -> rex -> tex -> tax (length 4)
    expected = 4

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ Multiple paths test passed!")


def test_both_algorithms_agree():
    """Test that both BFS and bidirectional give same result."""
    begin = "hit"
    end = "cog"
    words = ["hot", "dot", "dog", "lot", "log", "cog"]

    result1 = word_ladder_bfs(begin, end, words)
    result2 = word_ladder_bidirectional(begin, end, words)

    assert result1 == result2, f"Algorithms disagree: {result1} vs {result2}"
    print("✓ Both algorithms agree test passed!")


def test_with_path_finding():
    """Test the path-finding variant."""
    begin = "hit"
    end = "cog"
    words = ["hot", "dot", "dog", "lot", "log", "cog"]

    paths = word_ladder_with_path(begin, end, words)

    assert len(paths) > 0, "Should find at least one path"

    # All paths should be same length (shortest)
    if paths:
        min_len = min(len(p) for p in paths)
        max_len = max(len(p) for p in paths)
        assert min_len == max_len, "All returned paths should be shortest"

        # Verify path structure
        for path in paths:
            assert path[0] == begin, f"Path should start with {begin}"
            assert path[-1] == end, f"Path should end with {end}"

            # Verify each step differs by one letter
            for i in range(len(path) - 1):
                diff_count = sum(c1 != c2 for c1, c2 in zip(path[i], path[i+1]))
                assert diff_count == 1, f"Steps {path[i]} and {path[i+1]} differ by {diff_count} letters"

    print("✓ Path finding test passed!")
    print(f"  Found {len(paths)} shortest path(s):")
    for path in paths[:3]:  # Show first 3 paths
        print(f"    {' -> '.join(path)}")


def test_no_path_exists():
    """Test when no valid transformation path exists."""
    begin = "qa"
    end = "sq"
    words = ["qa", "sq"]

    # These words both exist but differ in multiple positions
    # so no direct transformation is possible
    result = word_ladder(begin, end, words)
    expected = 0  # No valid transformation path

    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ No path exists test passed!")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "=" * 60)
    print("Running Word Ladder Test Suite")
    print("=" * 60 + "\n")

    test_basic_transformation()
    test_no_transformation()
    test_single_step()
    test_already_at_target()
    test_longer_sequence()
    test_multiple_paths()
    test_both_algorithms_agree()
    test_with_path_finding()
    test_no_path_exists()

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

    begin = "hit"
    end = "cog"
    words = ["hot", "dot", "dog", "lot", "log", "cog"]

    print(f"Begin word: {begin}")
    print(f"End word: {end}")
    print(f"Dictionary: {words}")
    print()

    print("Using standard BFS...")
    result_bfs = word_ladder_bfs(begin, end, words)
    print(f"Shortest transformation length: {result_bfs}")

    print("\nUsing bidirectional BFS...")
    result_bi = word_ladder_bidirectional(begin, end, words)
    print(f"Shortest transformation length: {result_bi}")

    print("\nFinding actual transformation paths...")
    paths = word_ladder_with_path(begin, end, words)
    print(f"Found {len(paths)} shortest path(s) of length {len(paths[0]) if paths else 0}:")
    for i, path in enumerate(paths, 1):
        print(f"  Path {i}: {' -> '.join(path)}")

    print("\n" + "=" * 60)
    print("Demo complete! All approaches work beautifully! ✨")
    print("=" * 60)
