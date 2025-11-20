# Problem 1: LRU Cache Implementation

## Problem Statement
Design and implement an LRU (Least Recently Used) cache supporting O(1) get and put operations. When capacity is reached, evict the least recently used item.

## Approach
Standard solution using hash map and doubly linked list:
- **Hash map**: Provides O(1) key lookup
- **Doubly linked list**: Maintains LRU order, allows O(1) removal and insertion
- **Dummy head/tail**: Simplifies edge cases

The most recently used items are kept near the head, least recently used near the tail.

## Implementation Details
- `get(key)`: Look up in hash map, move to front if found, return -1 if not found
- `put(key, value)`: If key exists, update and move to front. If new key and at capacity, evict tail node
- Both operations are O(1) time complexity
- Space complexity: O(capacity)

## Test Results
All test cases passed:
- Basic operations with eviction
- Updating existing keys
- Single capacity edge case
- Access pattern determining eviction order

## Complexity
- Time: O(1) for both get and put
- Space: O(capacity)
