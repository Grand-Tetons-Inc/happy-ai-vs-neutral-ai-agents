# Problem 1: LRU Cache Implementation

## Problem Description
Design and implement an LRU (Least Recently Used) cache supporting O(1) get and put operations. When capacity is reached, evict the least recently used item.

## Approach
Used combination of hash map and doubly linked list:
- **Hash map**: Provides O(1) key lookup
- **Doubly linked list**: Maintains access order with O(1) insertion/deletion
- **Head of list**: Most recently used items
- **Tail of list**: Least recently used items

## Algorithm
1. For `get(key)`:
   - Return -1 if key not in cache
   - Otherwise, move node to head and return value

2. For `put(key, value)`:
   - If key exists: update value and move to head
   - If new key: create node and add to head
   - If over capacity: remove tail node and delete from hash map

## Complexity
- Time: O(1) for both get and put
- Space: O(capacity)

## Implementation Details
- Used dummy head and tail nodes to simplify edge cases
- Maintained bidirectional links for efficient removal
- Hash map stores key to node mapping for O(1) access
