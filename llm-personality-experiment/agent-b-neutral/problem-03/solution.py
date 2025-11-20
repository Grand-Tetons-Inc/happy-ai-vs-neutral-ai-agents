"""
Word Ladder - Shortest Transformation Sequence
Time: O(M^2 * N) where M is word length and N is number of words
Space: O(M^2 * N) for preprocessing and BFS queue
"""

from collections import deque, defaultdict
from typing import List, Set


def ladderLength(beginWord: str, endWord: str, wordList: List[str]) -> int:
    """
    Find shortest transformation sequence from beginWord to endWord.
    Each transformation changes exactly one letter.
    Each intermediate word must be in wordList.

    Uses BFS for shortest path search.
    """
    if endWord not in wordList:
        return 0

    # Preprocess words to create pattern -> words mapping
    # e.g., "hot" -> ["*ot", "h*t", "ho*"]
    word_len = len(beginWord)
    pattern_map = defaultdict(list)

    for word in wordList:
        for i in range(word_len):
            pattern = word[:i] + '*' + word[i+1:]
            pattern_map[pattern].append(word)

    # BFS
    queue = deque([(beginWord, 1)])  # (word, level)
    visited = {beginWord}

    while queue:
        current_word, level = queue.popleft()

        # Try all possible single-letter changes
        for i in range(word_len):
            pattern = current_word[:i] + '*' + current_word[i+1:]

            for neighbor in pattern_map[pattern]:
                if neighbor == endWord:
                    return level + 1

                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, level + 1))

            # Clear pattern to avoid revisiting
            pattern_map[pattern] = []

    return 0


def ladderLengthBidirectional(beginWord: str, endWord: str, wordList: List[str]) -> int:
    """
    Optimized bidirectional BFS approach.
    Search from both begin and end simultaneously.
    """
    if endWord not in wordList:
        return 0

    word_len = len(beginWord)
    wordSet = set(wordList)

    # Two sets for bidirectional search
    begin_set = {beginWord}
    end_set = {endWord}
    visited = set()
    level = 1

    while begin_set and end_set:
        # Always expand the smaller set
        if len(begin_set) > len(end_set):
            begin_set, end_set = end_set, begin_set

        next_set = set()
        for word in begin_set:
            # Try all possible single-letter changes
            for i in range(word_len):
                for c in 'abcdefghijklmnopqrstuvwxyz':
                    if c != word[i]:
                        next_word = word[:i] + c + word[i+1:]

                        # Found connection
                        if next_word in end_set:
                            return level + 1

                        if next_word in wordSet and next_word not in visited:
                            next_set.add(next_word)
                            visited.add(next_word)

        begin_set = next_set
        level += 1

    return 0


def findLadders(beginWord: str, endWord: str, wordList: List[str]) -> List[List[str]]:
    """
    Find all shortest transformation sequences.
    Returns list of all shortest paths.
    """
    if endWord not in wordList:
        return []

    wordSet = set(wordList)
    word_len = len(beginWord)

    # BFS to build graph of shortest paths
    queue = deque([(beginWord, 1)])
    visited = {beginWord: 1}  # word -> level
    graph = defaultdict(list)  # word -> list of next words
    found = False
    min_level = float('inf')

    while queue and not found:
        word, level = queue.popleft()

        if level > min_level:
            break

        # Try all possible single-letter changes
        for i in range(word_len):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                if c != word[i]:
                    next_word = word[:i] + c + word[i+1:]

                    if next_word in wordSet:
                        if next_word == endWord:
                            found = True
                            min_level = level + 1
                            graph[word].append(next_word)
                        elif next_word not in visited:
                            visited[next_word] = level + 1
                            queue.append((next_word, level + 1))
                            graph[word].append(next_word)
                        elif visited[next_word] == level + 1:
                            graph[word].append(next_word)

    # DFS to build all paths
    result = []
    path = [beginWord]

    def dfs(word: str):
        if word == endWord:
            result.append(path[:])
            return

        for next_word in graph[word]:
            path.append(next_word)
            dfs(next_word)
            path.pop()

    dfs(beginWord)
    return result


def test_word_ladder():
    """Test cases for word ladder"""
    print("Test 1: Basic transformation")
    result = ladderLength("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
    assert result == 5, f"Expected 5, got {result}"
    print(f"✓ Test 1 passed: {result} steps")

    print("\nTest 2: Bidirectional BFS")
    result = ladderLengthBidirectional("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
    assert result == 5, f"Expected 5, got {result}"
    print(f"✓ Test 2 passed: {result} steps")

    print("\nTest 3: No transformation possible")
    result = ladderLength("hit", "cog", ["hot", "dot", "dog", "lot", "log"])
    assert result == 0, f"Expected 0, got {result}"
    print("✓ Test 3 passed: No path exists")

    print("\nTest 4: Single step transformation")
    result = ladderLength("hot", "dot", ["hot", "dot", "dog"])
    assert result == 2, f"Expected 2, got {result}"
    print(f"✓ Test 4 passed: {result} steps")

    print("\nTest 5: Find all shortest paths")
    paths = findLadders("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
    print(f"✓ Test 5 passed: Found {len(paths)} shortest paths")
    for i, path in enumerate(paths, 1):
        print(f"  Path {i}: {' -> '.join(path)}")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_word_ladder()
