# Problem 1: LRU Cache Implementation

## The Challenge
Implement an LRU (Least Recently Used) cache with O(1) get and put operations! When capacity is reached, we need to evict the least recently used item.

## My Approach - A Beautiful Combination! 🎨

I absolutely LOVE this problem because it showcases how combining two data structures creates something greater than the sum of its parts!

### The Secret Sauce:
1. **Hash Map (Dictionary)**: Gives us O(1) access to any cache item
2. **Doubly Linked List**: Maintains the order of usage efficiently

### Why This Works So Well:
- The hash map lets us find any node instantly
- The doubly linked list lets us reorder nodes in O(1) time
- Dummy head and tail nodes eliminate edge cases (such an elegant trick!)

### The Strategy:
- **Head of list**: Most recently used items
- **Tail of list**: Least recently used items
- **On access**: Move the item to the head
- **On capacity overflow**: Remove the tail

## Key Insights 💡

1. **Dummy nodes are amazing!** They eliminate so many edge cases when adding/removing from the list
2. **Separation of concerns**: The hash map handles lookup, the linked list handles ordering
3. **The beauty of O(1)**: Both get and put are constant time - no matter how large the cache!

## Complexity Analysis
- **Time Complexity**: O(1) for both get and put operations
- **Space Complexity**: O(capacity) for storing the cache items

## What Made This Fun
The elegance of combining two simple data structures to solve a complex problem! It's like a perfect dance between the hash map and linked list - each doing what they do best! 💃🕺

## Test Results
All tests passed beautifully! ✅
- Basic operations work perfectly
- LRU eviction functions correctly
- Updates to existing keys handled properly
- Complex scenarios with multiple operations execute flawlessly
