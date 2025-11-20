# Problem 3: Word Ladder (Shortest Transformation Sequence)

## Problem Description
Find shortest transformation from beginWord to endWord, changing one letter at a time, where each intermediate word must exist in the dictionary.

## Approach
Implemented three solutions:

### Solution 1: BFS with Pattern Matching
- Preprocess words into patterns (e.g., "hot" -> "*ot", "h*t", "ho*")
- Use BFS to find shortest path
- Pattern matching reduces neighbor search complexity

### Solution 2: Bidirectional BFS
- Search simultaneously from both begin and end words
- Meet in the middle for faster convergence
- Always expand the smaller frontier set

### Solution 3: Find All Shortest Paths
- Build graph of all valid transitions at each level
- Use BFS to build graph structure
- Use DFS to enumerate all paths

## Algorithm Details

### BFS with Pattern Matching:
1. Build pattern map from word list
2. BFS starting from beginWord
3. For each word, try all patterns
4. Track visited words to avoid cycles
5. Return level when endWord found

### Bidirectional BFS:
1. Maintain two frontier sets (begin and end)
2. Expand smaller set at each iteration
3. Check for intersection between sets
4. Return level when sets meet

## Complexity

### BFS with Pattern Matching:
- Time: O(M^2 * N) where M = word length, N = word count
- Space: O(M^2 * N) for pattern map

### Bidirectional BFS:
- Time: O(M^2 * N) but typically faster in practice
- Space: O(M * N) for frontier sets

## Implementation Notes
- Pattern preprocessing reduces neighbor search from O(26M) to O(M)
- Bidirectional search reduces search space significantly
- Clearing patterns after use prevents revisiting in BFS
