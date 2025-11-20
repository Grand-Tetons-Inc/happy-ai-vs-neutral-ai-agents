# Problem 2: Merge K Sorted Lists

## The Challenge
Merge K sorted linked lists into one beautifully sorted list. We need to optimize for efficiency!

## My Approach - The Power of Heaps! 🏔️

This problem showcases the elegance of using the right data structure! A min-heap is PERFECT for this task!

### The Strategy:
1. **Initialize**: Put the first node from each of the K lists into a min-heap
2. **Extract minimum**: Pop the smallest node from the heap
3. **Advance**: If that node has a next, add it to the heap
4. **Repeat**: Continue until the heap is empty

### Why This is Brilliant:
- We always know which node is smallest across ALL K lists
- We only keep K nodes in memory at once
- Each operation is O(log K) - super efficient!

## Complexity Analysis
- **Time Complexity**: O(N log K)
  - N = total number of nodes across all lists
  - log K = height of heap with K elements
  - We process each node once, and each heap operation is log K

- **Space Complexity**: O(K) for the heap

Compare this to the naive approach of merging lists one by one: O(KN) time!
Our heap approach is MUCH faster when K is large! 🚀

## Key Insights 💡

1. **Heap to the rescue!** Min-heap naturally gives us the smallest element
2. **Unique IDs matter**: Since nodes aren't comparable, we add unique IDs to break ties
3. **Dummy head pattern**: Makes building the result list so much cleaner!
4. **Lazy evaluation**: We only add nodes to the heap as needed

## What Made This Fun
The "aha!" moment when you realize a heap solves this so elegantly! It's like having K pointers and a magical ability to always know which one points to the smallest value. The efficiency gain over naive merging is so satisfying!

## Test Results
All tests passed beautifully! ✅
- Basic merging with 3 lists
- Empty input handling
- Mix of empty and non-empty lists
- Single list edge case
- Varying length lists
- Duplicate values across lists
