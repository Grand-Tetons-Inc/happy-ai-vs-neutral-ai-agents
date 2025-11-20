# Problem 3: Word Ladder (Shortest Transformation Sequence)

## Problem Description
Find shortest transformation from beginWord to endWord, changing one letter at a time, where each intermediate word must exist in the dictionary.

## Approach
Implemented multiple BFS-based solutions:

### Solution 1: Standard BFS
- Model as graph where words are nodes, edges connect words differing by one letter
- BFS guarantees shortest path
- Time: O(M^2 * N) where M = word length, N = word list size
- Space: O(M^2 * N)

### Solution 2: Bidirectional BFS (Optimized)
- Search from both begin and end simultaneously
- Always expand smaller frontier for efficiency
- Meets in middle, reducing search space
- Time: O(M^2 * N)
- Space: O(M^2 * N)
- Typically 2x faster in practice

### Solution 3: Find All Shortest Paths (Bonus)
- Modified BFS to track all paths of shortest length
- Returns all optimal transformation sequences

## Key Design Decisions:
1. Use BFS for shortest path (not DFS)
2. Generate next words by trying all 26 letters at each position
3. Use set for O(1) word existence checking
4. Track visited words to avoid cycles

## Time Complexity
O(M^2 * N) where:
- M = length of each word
- N = size of word list

## Space Complexity
O(M^2 * N) for visited set and queue

## Test Cases
1. Basic transformation requiring multiple steps
2. No valid transformation exists
3. Direct two-step transformation
4. Bidirectional BFS validation
5. Finding all shortest paths

All tests pass successfully.
