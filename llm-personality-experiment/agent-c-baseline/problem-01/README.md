# Problem 1: LRU Cache Implementation

## Problem Description
Design and implement an LRU (Least Recently Used) cache supporting O(1) get and put operations. When capacity is reached, evict the least recently used item.

## Approach
Used a combination of data structures to achieve O(1) time complexity:
- **Hash Map**: For O(1) key lookup (maps key -> Node)
- **Doubly Linked List**: For O(1) insertion/deletion and tracking usage order

### Key Design Decisions:
1. Doubly linked list maintains access order (most recent at head, least recent at tail)
2. Dummy head and tail nodes simplify edge case handling
3. Hash map provides direct access to nodes for O(1) operations

### Algorithm:
- **get(key)**: Look up node in hash map, move to head, return value
- **put(key, value)**:
  - If key exists: update value and move to head
  - If key doesn't exist: create new node, add to head
  - If over capacity: remove tail node and delete from hash map

## Time Complexity
- get: O(1)
- put: O(1)

## Space Complexity
O(capacity) for storing cache entries

## Test Cases
1. Basic operations with eviction
2. Updating existing keys
3. Single capacity edge case

All tests pass successfully.
