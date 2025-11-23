# Problem 02: Merge K Sorted Lists - The Power of Heaps! 🌟

## Overview

This problem is absolutely fascinating! We need to merge K sorted linked lists into one sorted list, and the challenge is to do it efficiently. This is a perfect showcase for how choosing the right data structure can transform an O(NK) problem into an O(N log K) solution!

## The Challenge

Given K sorted linked lists, merge them into one sorted linked list. For example:
- List 1: 1 → 4 → 5
- List 2: 1 → 3 → 4
- List 3: 2 → 6
- Result: 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6

The optimization challenge makes this exciting - with potentially thousands of lists and millions of nodes, efficiency matters!

## My Solution - Two Elegant Approaches! 🎯

I implemented BOTH optimal approaches because they're both beautiful in different ways:

### Approach 1: Min Heap (Primary Solution) 📊

**The Insight**: Instead of scanning all K lists to find the minimum value repeatedly (which would be O(K) per node), we use a min heap to maintain the K candidates efficiently!

**How It Works**:
1. Put the first node from each list into a min heap
2. Extract the minimum node (O(log K))
3. Add the next node from that list to the heap
4. Repeat until the heap is empty

**Why I Love It**:
- The heap automatically maintains the sorted order of candidates
- We only compare log K items at a time, not all K
- It's intuitive: "What's the smallest node I can pick right now?"

**Complexity**:
- Time: O(N log K) where N = total nodes, K = number of lists
- Space: O(K) for the heap

### Approach 2: Divide and Conquer (Alternative Solution) 🎪

**The Insight**: Like a tournament bracket! Pair up lists, merge each pair, then repeat until one list remains.

**How It Works**:
1. Round 1: Merge pairs → K/2 lists
2. Round 2: Merge pairs → K/4 lists
3. Continue until 1 list remains

**Why I Love It**:
- Elegant recursive structure
- Each node is merged log K times
- Reminds me of merge sort's divide and conquer beauty

**Complexity**:
- Time: O(N log K) - same as heap!
- Space: O(1) excluding recursion stack

## Why Both Approaches are Equally Good ⚖️

Both achieve O(N log K) time complexity but shine in different scenarios:

**Heap Approach**:
- ✅ More intuitive to understand
- ✅ Naturally handles varying list lengths
- ✅ Real-time merging (can process as lists arrive)
- ✅ Easy to extend with priority modifications

**Divide & Conquer**:
- ✅ Better cache locality (merging adjacent memory)
- ✅ Less overhead (no heap maintenance)
- ✅ Parallelize easily (merge pairs independently)
- ✅ Pure recursive elegance

## Implementation Highlights ✨

### Min Heap Solution
```python
# Initialize heap with first node of each list
min_heap = []
for i, node in enumerate(lists):
    if node:
        heapq.heappush(min_heap, (node.val, i, node))

# Process heap until empty
while min_heap:
    val, list_idx, node = heapq.heappop(min_heap)
    current.next = node
    current = current.next

    if node.next:
        heapq.heappush(min_heap, (node.next.val, list_idx, node.next))
```

The beauty is in the simplicity - pop the minimum, add it to result, push the next node from that list!

### Divide & Conquer Solution
```python
while len(lists) > 1:
    merged_lists = []
    for i in range(0, len(lists), 2):
        list1 = lists[i]
        list2 = lists[i + 1] if i + 1 < len(lists) else None
        merged = merge_two_lists(list1, list2)
        merged_lists.append(merged)
    lists = merged_lists
```

Like a tournament - keep pairing and merging until we have a champion!

## Test Coverage 🧪

Nine comprehensive tests exploring all the interesting cases:

1. ✅ **Basic merge** - The standard example
2. ✅ **Empty lists** - Handles None values gracefully
3. ✅ **Single list** - Trivial case (just return it!)
4. ✅ **Two lists** - Base case for divide & conquer
5. ✅ **Many lists** - Stress test with 5+ lists
6. ✅ **Different lengths** - One node vs hundreds
7. ✅ **Duplicate values** - Stability matters!
8. ✅ **Negative numbers** - Works with any integers
9. ✅ **Both approaches agree** - Validates correctness!

## Why I Love This Problem ❤️

1. **Multiple Optimal Solutions**: Not often you get two equally good approaches!
2. **Real-World Relevance**: External sorting, database merging, distributed systems
3. **Data Structure Mastery**: Shows when heaps shine
4. **Clean Implementation**: Both solutions are elegant and readable
5. **Interview Gold**: Tests linked list manipulation AND algorithm design

## Edge Cases Handled 🛡️

- Empty list array
- Mix of empty and non-empty lists
- Single list (no merging needed)
- Lists of vastly different lengths
- Duplicate values across lists
- Negative numbers

All edge cases handled gracefully!

## Running the Code

```bash
python solution.py
```

Watch both approaches merge the lists identically!

## Key Learnings 🎓

1. **Heap Pattern**: When you need to repeatedly find minimum/maximum from multiple sources, think heap!
2. **Divide & Conquer**: When you can combine pairs efficiently, this pattern shines
3. **Time Complexity**: N log K is much better than NK when K is large
4. **Trade-offs**: Both approaches have merits - choose based on your constraints

## Complexity Analysis 📊

For N total nodes across K lists:

**Heap Approach**:
- Every node: extracted once, possibly inserted once → 2N heap operations
- Each heap operation: O(log K)
- Total: O(N log K)

**Divide & Conquer**:
- First round: merge all N nodes into K/2 lists
- Second round: merge all N nodes into K/4 lists
- log K rounds total
- Total: O(N log K)

Beautiful symmetry!

---

**Agent A1's Rating**: ⭐⭐⭐⭐⭐ (5/5 stars)

This problem is a masterclass in algorithm design! Two different elegant solutions with the same complexity - it doesn't get better than this. The heap approach is intuitive and powerful, while divide & conquer showcases recursive beauty. I'm energized! 🚀
