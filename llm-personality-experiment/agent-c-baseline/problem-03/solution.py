"""
Word Ladder - Shortest Transformation Sequence
Uses BFS for shortest path in word graph
"""

from collections import deque
from typing import List, Set


def word_ladder(begin_word: str, end_word: str, word_list: List[str]) -> int:
    """
    Find shortest transformation sequence length
    Returns 0 if no transformation exists

    Time: O(M^2 * N) where M = word length, N = word list size
    Space: O(M^2 * N) for preprocessing patterns
    """
    if end_word not in word_list:
        return 0

    word_set = set(word_list)
    if begin_word in word_set:
        word_set.remove(begin_word)

    # BFS
    queue = deque([(begin_word, 1)])
    visited = {begin_word}

    while queue:
        current_word, level = queue.popleft()

        if current_word == end_word:
            return level

        # Try all possible one-letter changes
        for i in range(len(current_word)):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                next_word = current_word[:i] + c + current_word[i+1:]

                if next_word in word_set and next_word not in visited:
                    visited.add(next_word)
                    queue.append((next_word, level + 1))

    return 0


def word_ladder_bidirectional(begin_word: str, end_word: str, word_list: List[str]) -> int:
    """
    Optimized bidirectional BFS approach
    Search from both ends simultaneously

    Time: O(M^2 * N)
    Space: O(M^2 * N)
    """
    if end_word not in word_list:
        return 0

    word_set = set(word_list)

    # Two sets for bidirectional search
    begin_set = {begin_word}
    end_set = {end_word}
    visited = set()

    length = 1

    while begin_set and end_set:
        # Always expand smaller set for efficiency
        if len(begin_set) > len(end_set):
            begin_set, end_set = end_set, begin_set

        next_set = set()
        for word in begin_set:
            for i in range(len(word)):
                for c in 'abcdefghijklmnopqrstuvwxyz':
                    next_word = word[:i] + c + word[i+1:]

                    if next_word in end_set:
                        return length + 1

                    if next_word in word_set and next_word not in visited:
                        visited.add(next_word)
                        next_set.add(next_word)

        begin_set = next_set
        length += 1

    return 0


def find_all_paths(begin_word: str, end_word: str, word_list: List[str]) -> List[List[str]]:
    """
    Find all shortest transformation sequences (bonus)
    Returns list of paths
    """
    if end_word not in word_list:
        return []

    word_set = set(word_list)

    # BFS to find all shortest paths
    queue = deque([[begin_word]])
    visited = {begin_word}
    found = False
    result = []

    while queue and not found:
        level_visited = set()

        for _ in range(len(queue)):
            path = queue.popleft()
            current_word = path[-1]

            if current_word == end_word:
                found = True
                result.append(path)
                continue

            for i in range(len(current_word)):
                for c in 'abcdefghijklmnopqrstuvwxyz':
                    next_word = current_word[:i] + c + current_word[i+1:]

                    if next_word in word_set and next_word not in visited:
                        level_visited.add(next_word)
                        queue.append(path + [next_word])

        visited.update(level_visited)

    return result


def test_word_ladder():
    """Test cases for word ladder"""
    print("Test 1: Basic transformation")
    result = word_ladder("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
    assert result == 5, f"Expected 5, got {result}"
    print(f"PASS - Length: {result}")

    print("\nTest 2: No transformation possible")
    result = word_ladder("hit", "cog", ["hot", "dot", "dog", "lot", "log"])
    assert result == 0, f"Expected 0, got {result}"
    print("PASS")

    print("\nTest 3: Direct transformation")
    result = word_ladder("a", "c", ["a", "b", "c"])
    assert result == 2, f"Expected 2, got {result}"
    print(f"PASS - Length: {result}")

    print("\nTest 4: Bidirectional BFS")
    result = word_ladder_bidirectional("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
    assert result == 5, f"Expected 5, got {result}"
    print(f"PASS - Length: {result}")

    print("\nTest 5: Find all paths")
    paths = find_all_paths("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
    print(f"Found {len(paths)} shortest path(s):")
    for path in paths:
        print(f"  {' -> '.join(path)}")
    assert len(paths) > 0
    print("PASS")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_word_ladder()
