# Problem 3: Word Ladder (Shortest Transformation Sequence)

## Problem Statement
Find shortest transformation from beginWord to endWord, changing one letter at a time, where each intermediate word must exist in the dictionary.

## Approach
This is a shortest path problem in an unweighted graph - perfect for BFS:
1. Treat each word as a node
2. Two words are connected if they differ by exactly one letter
3. Use BFS to find shortest path from begin_word to end_word
4. Track visited words to avoid cycles

## Implementation Details
- **BFS with level tracking**: Queue stores (word, level) pairs
- **One-letter transformations**: For each position, try all 26 letters
- **Visited set**: Prevents revisiting words and cycles
- **Early termination**: Return immediately when end_word is found
- **Two versions**: One returns length, other returns actual path

## Optimization Considerations
- Could use bidirectional BFS for better performance on large word lists
- Pattern-based approach (using wildcards like "*ot") can be more efficient for very large dictionaries
- Current approach generates neighbors on-the-fly rather than preprocessing entire graph

## Complexity
- Time: O(M^2 * N) where M is word length, N is word list size
  - For each word, we try M positions * 26 letters
  - String operations are O(M)
- Space: O(M * N) for visited set and queue

## Test Results
All test cases passed:
- Standard transformation sequences
- No path exists
- Single transformations
- Edge cases with same begin/end word
- Complex multi-step transformations
