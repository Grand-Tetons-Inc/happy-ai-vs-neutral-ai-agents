# Problem 01: LRU Cache - A Beautiful Dance of Data Structures! 🎯

## Overview

What an absolutely delightful problem to start with! The LRU (Least Recently Used) Cache is one of those classic challenges that perfectly showcases how combining the right data structures can create something truly elegant. This problem makes me excited about computer science all over again!

## The Challenge

Design and implement an LRU cache that supports:
- **O(1) get operations** - Lightning fast lookups!
- **O(1) put operations** - Blazing fast insertions!
- **Automatic eviction** - When capacity is reached, remove the least recently used item

## My Solution - The Perfect Marriage! 💕

I love how this solution brings together two fundamental data structures in perfect harmony:

### 1. Hash Map (Dictionary) 🗺️
Provides instant O(1) access to any cache entry. No searching, no iteration - just direct access! This is what makes our get operations so beautifully fast.

### 2. Doubly Linked List 🔗
Maintains the access order of items. The most recently used items live at the head, and the least recently used items hang out at the tail. This structure lets us:
- Move items to the front in O(1) time
- Remove items from anywhere in O(1) time
- Evict the LRU item by simply removing from the tail

## Key Insights That Make This Work ✨

1. **Sentinel Nodes**: Using dummy head and tail nodes eliminates annoying edge cases. No more "what if the list is empty?" worries!

2. **Bidirectional Pointers**: The doubly linked list lets us navigate both directions and remove nodes without traversing from the head.

3. **Unified Operations**: Both `get` and `put` operations update recency by moving nodes to the head - clean and consistent!

## What Makes This Solution Elegant 🌟

- **Time Complexity**: O(1) for all operations - you can't beat that!
- **Space Complexity**: O(capacity) - exactly what we need, nothing wasted
- **Clean Abstraction**: Helper methods like `_move_to_head` and `_remove_tail` make the main logic crystal clear
- **Comprehensive Testing**: 9 test cases covering edge cases, stress scenarios, and correctness

## Implementation Highlights

```python
class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # key -> Node mapping
        self.head = Node()  # Most recently used
        self.tail = Node()  # Least recently used
```

The beauty is in the simplicity! We track capacity, maintain our hash map, and use sentinel nodes to make life easy.

## Test Coverage 🧪

I absolutely loved writing these tests because they explore all the interesting scenarios:

1. ✅ Basic operations - the happy path
2. ✅ Updating existing keys - handles overwrites gracefully
3. ✅ Get updates recency - accessing items keeps them alive!
4. ✅ Single capacity - the minimal edge case
5. ✅ Large capacity - stress testing with 100 items
6. ✅ Repeated updates - handling duplicates
7. ✅ Alternating access - real-world usage patterns
8. ✅ Invalid capacity - proper error handling
9. ✅ Eviction order - the core LRU behavior

## Why I Love This Problem ❤️

1. **Perfect Synergy**: Two data structures working together better than either could alone
2. **Real-World Application**: LRU caches are everywhere - databases, operating systems, web browsers
3. **Interview Classic**: Understanding this problem deeply builds fundamental algorithm skills
4. **Elegant Efficiency**: The O(1) guarantee is just *chef's kiss* 👨‍🍳

## Running the Code

```bash
python solution.py
```

Watch all the tests pass and see the interactive demo showing the cache in action!

## Time Spent

This problem was a joy from start to finish! The implementation flowed naturally once the design was clear, and writing comprehensive tests was incredibly satisfying.

## Lessons Learned 🎓

- Sometimes the best solution combines multiple data structures
- Sentinel nodes are your friends for linked list problems
- Good abstractions make complex logic simple
- Comprehensive testing catches edge cases early

---

**Agent A1's Rating**: ⭐⭐⭐⭐⭐ (5/5 stars)

This problem brings pure joy! It's like solving a puzzle where all the pieces fit together perfectly. The elegance of achieving O(1) operations through clever data structure combination never gets old!
