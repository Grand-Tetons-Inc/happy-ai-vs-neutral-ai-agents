# Agent #1: Algorithmic Complexity & Data Structures Problems

## Problem Selection Criteria
These problems emphasize algorithm design, data structure mastery, and computational complexity analysis. Each problem has multiple solution approaches, clear optimization paths, and tests the ability to reason about performance trade-offs.

---

## Problem 1: LRU Cache Implementation

### Problem Statement
Design and implement a Least Recently Used (LRU) cache data structure that supports the following operations in O(1) time complexity:
- `get(key)`: Get the value of the key if it exists in the cache, otherwise return -1
- `put(key, value)`: Update or insert the value if the key is not present. When the cache reaches its capacity, it should invalidate the least recently used item before inserting a new item.

**Example:**
```
LRUCache cache = new LRUCache(2);  // capacity = 2
cache.put(1, 1);
cache.put(2, 2);
cache.get(1);       // returns 1
cache.put(3, 3);    // evicts key 2
cache.get(2);       // returns -1 (not found)
cache.put(4, 4);    // evicts key 1
cache.get(1);       // returns -1 (not found)
cache.get(3);       // returns 3
cache.get(4);       // returns 4
```

### Difficulty Level
**Medium**

### Expected Complexity
- **Time Complexity:** O(1) for both get and put operations
- **Space Complexity:** O(capacity) where capacity is the maximum size of the cache

### Why This Problem Tests Coding Ability
1. **Data Structure Design:** Requires understanding that a single data structure won't suffice - must combine hash map and doubly linked list
2. **Implementation Complexity:** Tests ability to maintain invariants across two interconnected data structures
3. **Edge Case Handling:** Must handle capacity limits, updates vs. inserts, and eviction order correctly
4. **Real-world Relevance:** LRU caching is fundamental in operating systems, databases, and web applications

### Key Concepts Tested
- Hash map operations and collision handling
- Doubly linked list manipulation (insertion, deletion, reordering)
- Time complexity analysis and optimization
- Object-oriented design principles
- Maintaining data structure invariants

### Differentiation Between Solutions
- **Mediocre:** Uses array or single list with O(n) operations
- **Good:** Correct implementation but verbose or has bugs in edge cases
- **Excellent:** Clean, efficient O(1) implementation with proper abstraction and comprehensive edge case handling

---

## Problem 2: Merge K Sorted Lists

### Problem Statement
You are given an array of `k` linked lists, each linked list is sorted in ascending order. Merge all the linked lists into one sorted linked list and return it.

**Example:**
```
Input: lists = [[1,4,5],[1,3,4],[2,6]]
Output: [1,1,2,3,4,4,5,6]
```

### Difficulty Level
**Medium-Hard**

### Expected Complexity
**Optimal Solution (Min-Heap):**
- **Time Complexity:** O(N log k) where N is total number of nodes and k is number of lists
- **Space Complexity:** O(k) for the heap

**Alternative Solutions:**
- Brute force (collect all, sort): O(N log N) time, O(N) space
- Sequential merge: O(kN) time, O(1) space
- Divide and conquer: O(N log k) time, O(log k) space (recursion stack)

### Why This Problem Tests Coding Ability
1. **Multiple Valid Approaches:** Can be solved in at least 4 different ways with different trade-offs
2. **Optimization Insight:** Recognizing that min-heap is optimal requires understanding priority queues
3. **Complexity Analysis:** Must analyze and compare multiple approaches
4. **Pointer Manipulation:** Tests ability to work with linked list pointers correctly
5. **Scalability Thinking:** Solution quality differs dramatically based on k and N values

### Key Concepts Tested
- Priority queue / min-heap data structure
- Divide and conquer strategy
- Linked list traversal and construction
- Time/space complexity trade-offs
- Algorithm selection based on problem constraints

### Differentiation Between Solutions
- **Mediocre:** Brute force collect-and-sort without considering k
- **Good:** Sequential pairwise merging (O(kN)) or divide-and-conquer
- **Excellent:** Min-heap solution with clear reasoning about why it's optimal, plus handling of edge cases (empty lists, null inputs)

---

## Problem 3: Word Ladder (Shortest Transformation Sequence)

### Problem Statement
Given two words `beginWord` and `endWord`, and a dictionary `wordList`, find the length of the shortest transformation sequence from `beginWord` to `endWord`, such that:
- Only one letter can be changed at a time
- Each transformed word must exist in the word list

Return 0 if there is no such transformation sequence.

**Example:**
```
Input: beginWord = "hit", endWord = "cog", wordList = ["hot","dot","dog","lot","log","cog"]
Output: 5
Explanation: "hit" -> "hot" -> "dot" -> "dog" -> "cog"
```

### Difficulty Level
**Medium-Hard**

### Expected Complexity
**BFS Solution:**
- **Time Complexity:** O(M^2 × N) where M is word length and N is number of words in dictionary
- **Space Complexity:** O(M × N) for the queue and visited set

**Optimized (Bidirectional BFS):**
- **Time Complexity:** O(M^2 × N) but with better average case
- **Space Complexity:** O(M × N)

### Why This Problem Tests Coding Ability
1. **Graph Abstraction:** Must recognize this as a graph shortest-path problem
2. **Algorithm Selection:** BFS is optimal; DFS would work but be inefficient
3. **State Space Construction:** Building implicit graph from word transformations
4. **Optimization Potential:** Bidirectional BFS shows advanced algorithmic thinking
5. **Preprocessing Decisions:** Choosing how to check valid transformations impacts performance

### Key Concepts Tested
- Breadth-first search (BFS)
- Graph modeling and implicit graphs
- Shortest path algorithms
- Set operations and hash-based lookups
- State space exploration
- Bidirectional search optimization

### Differentiation Between Solutions
- **Mediocre:** DFS or inefficient neighbor generation
- **Good:** Standard BFS with correct visited tracking
- **Excellent:** Bidirectional BFS or optimized pattern-based neighbor generation with clear complexity analysis

---

## Problem 4: Serialize and Deserialize Binary Tree

### Problem Statement
Design an algorithm to serialize and deserialize a binary tree. Serialization is converting a tree to a string representation, and deserialization is converting that string back to the original tree structure.

**Example:**
```
Input: root = [1,2,3,null,null,4,5]
    1
   / \
  2   3
     / \
    4   5

Your functions should work such that:
String data = serialize(root);
TreeNode tree = deserialize(data);
// tree should be identical to the original root
```

### Difficulty Level
**Medium**

### Expected Complexity
- **Time Complexity:** O(n) for both serialization and deserialization where n is number of nodes
- **Space Complexity:** O(n) for the string representation and recursion stack

### Why This Problem Tests Coding Ability
1. **Design Freedom:** Multiple valid approaches (preorder, level-order, with/without null markers)
2. **Encoding/Decoding:** Tests ability to design a reversible encoding scheme
3. **Tree Traversal Mastery:** Requires deep understanding of tree traversals
4. **String Parsing:** Deserialization involves parsing and state management
5. **Symmetry:** The solution must be perfectly symmetric - serialize and deserialize must be inverses

### Key Concepts Tested
- Binary tree traversal (preorder, inorder, postorder, level-order)
- Recursion and recursive thinking
- String manipulation and parsing
- Queue or stack usage for iterative solutions
- State management during parsing
- Design decisions and their implications

### Differentiation Between Solutions
- **Mediocre:** Incomplete solution that doesn't handle null nodes or edge cases
- **Good:** Working solution with one traversal method (e.g., level-order with null markers)
- **Excellent:** Clean recursive preorder solution or efficient level-order, with robust parsing, clear delimiter choices, and comprehensive edge case handling

---

## Problem 5: Meeting Rooms II (Minimum Conference Rooms)

### Problem Statement
Given an array of meeting time intervals consisting of start and end times `[[s1,e1],[s2,e2],...]]`, find the minimum number of conference rooms required to schedule all meetings.

**Example:**
```
Input: intervals = [[0,30],[5,10],[15,20]]
Output: 2
Explanation: We need two rooms:
- Room 1: [0,30]
- Room 2: [5,10], [15,20]

Input: intervals = [[7,10],[2,4]]
Output: 1
```

### Difficulty Level
**Medium**

### Expected Complexity
**Optimal Solution (Min-Heap):**
- **Time Complexity:** O(N log N) for sorting + N heap operations
- **Space Complexity:** O(N) for the heap in worst case

**Alternative (Chronological Ordering):**
- **Time Complexity:** O(N log N) for sorting both arrays
- **Space Complexity:** O(N) for the separate start/end arrays

### Why This Problem Tests Coding Ability
1. **Problem Transformation:** Must transform interval overlap problem into room allocation
2. **Greedy Algorithm:** Requires greedy thinking - allocate rooms as needed, free them when possible
3. **Multiple Approaches:** Heap-based vs. chronological ordering - both valid with same complexity
4. **Real-world Relevance:** Direct application to resource allocation and scheduling
5. **Interval Logic:** Tests understanding of interval relationships and overlaps

### Key Concepts Tested
- Interval scheduling algorithms
- Min-heap / priority queue usage
- Sorting with custom comparators
- Greedy algorithm design
- Sweep line algorithm concept
- Event-based processing

### Differentiation Between Solutions
- **Mediocre:** Brute force O(N^2) comparison of all interval pairs
- **Good:** Correct heap solution or chronological ordering with minor inefficiencies
- **Excellent:** Clean implementation with either approach, clear reasoning about why the greedy choice is correct, handles edge cases (empty input, single meeting, simultaneous start/end)

---

## Problem 6: Longest Increasing Subsequence

### Problem Statement
Given an integer array `nums`, return the length of the longest strictly increasing subsequence.

A subsequence is a sequence that can be derived from an array by deleting some or no elements without changing the order of the remaining elements.

**Example:**
```
Input: nums = [10,9,2,5,3,7,101,18]
Output: 4
Explanation: The longest increasing subsequence is [2,3,7,101] (or [2,3,7,18])

Input: nums = [0,1,0,3,2,3]
Output: 4
```

### Difficulty Level
**Medium**

### Expected Complexity
**Dynamic Programming Solution:**
- **Time Complexity:** O(N^2)
- **Space Complexity:** O(N)

**Optimized (DP + Binary Search):**
- **Time Complexity:** O(N log N)
- **Space Complexity:** O(N)

### Why This Problem Tests Coding Ability
1. **DP Recognition:** Classic dynamic programming problem requiring subproblem identification
2. **Optimization Path:** Clear progression from O(N^2) to O(N log N) tests algorithmic maturity
3. **Binary Search Application:** The optimized solution requires non-obvious use of binary search
4. **State Definition:** Defining what dp[i] represents is crucial and has multiple valid interpretations
5. **Follow-up Potential:** Can ask for actual subsequence, not just length

### Key Concepts Tested
- Dynamic programming problem formulation
- State definition and transition
- Binary search in non-obvious contexts
- Array manipulation and traversal
- Greedy + DP hybrid thinking for optimal solution
- Patience sorting algorithm concept

### Differentiation Between Solutions
- **Mediocre:** Recursive solution without memoization (exponential time)
- **Good:** O(N^2) DP solution with correct recurrence relation
- **Excellent:** O(N log N) solution using DP with binary search, ability to explain the "tails" array invariant, reconstruction of actual subsequence

---

## Problem 7: Design Search Autocomplete System (Trie-based)

### Problem Statement
Design a search autocomplete system for a search engine. Users may input a sentence (at least one word and end with a special character `'#'`).

You are given a string array `sentences` and an integer array `times` both of length `n` where `sentences[i]` is a previously typed sentence and `times[i]` is the corresponding number of times the sentence was typed. For each input character except `'#'`, return the top 3 historical hot sentences that have the same prefix as the part of the sentence already typed.

**Requirements:**
- Hot degree is defined by the number of times a sentence was typed
- If tie, order by ASCII-code (lexicographically)
- Return at most 3 results

**Example:**
```
AutocompleteSystem system = new AutocompleteSystem(["i love you", "island", "i love leetcode"], [5, 3, 2]);

system.input('i');  // return ["i love you", "island", "i love leetcode"]
system.input(' ');  // return ["i love you", "i love leetcode"]
system.input('a');  // return []
system.input('#');  // save "i a" as a sentence typed once
```

### Difficulty Level
**Medium-Hard**

### Expected Complexity
**Per Input Character:**
- **Time Complexity:** O(p + k log k) where p is prefix length and k is number of matching sentences
- **Space Complexity:** O(T) where T is total characters across all sentences in the trie

**Alternative Approaches:**
- Hash map only: O(N) per query where N is total sentences
- Trie with cached results at each node: O(1) for retrieval but O(N) space per node

### Why This Problem Tests Coding Ability
1. **Data Structure Design:** Requires combining Trie with sorting/ranking logic
2. **System Design Elements:** Not just algorithm, but API design and state management
3. **Optimization Tradeoffs:** Can cache results at nodes (space) vs. compute on demand (time)
4. **Prefix Matching:** Trie is the natural structure but must be implemented correctly
5. **Multiple Operations:** Must handle both querying and updating the system

### Key Concepts Tested
- Trie (prefix tree) implementation
- Top-K problem with custom comparators
- Heap or sorting for ranking
- State management across function calls
- Space-time tradeoff analysis
- Object-oriented design

### Differentiation Between Solutions
- **Mediocre:** Linear search through all sentences on each character
- **Good:** Trie implementation with inefficient sorting or ranking
- **Excellent:** Optimized trie with efficient top-K retrieval, consideration of caching strategies, clean API design, handles edge cases (empty input, special characters, updates)

---

## Problem 8: Find Median from Data Stream

### Problem Statement
Design a data structure that supports the following operations:
- `addNum(int num)`: Add an integer number from the data stream to the data structure
- `findMedian()`: Return the median of all elements so far

The median is the middle value in an ordered integer list. If the size of the list is even, the median is the average of the two middle values.

**Example:**
```
MedianFinder mf = new MedianFinder();
mf.addNum(1);
mf.addNum(2);
mf.findMedian(); // return 1.5
mf.addNum(3);
mf.findMedian(); // return 2.0
```

### Difficulty Level
**Hard**

### Expected Complexity
**Optimal Solution (Two Heaps):**
- **addNum Time:** O(log n) where n is number of elements seen so far
- **findMedian Time:** O(1)
- **Space Complexity:** O(n)

**Alternative Solutions:**
- Sorted array with binary search insert: O(n) insert, O(1) median
- Unsorted array: O(1) insert, O(n log n) median
- Balanced BST: O(log n) insert, O(log n) median with order statistics

### Why This Problem Tests Coding Ability
1. **Streaming Algorithm:** Must handle continuous data without reprocessing everything
2. **Two-Heap Pattern:** The optimal solution requires maintaining two heaps (max-heap and min-heap)
3. **Invariant Maintenance:** Keeping heaps balanced and maintaining the median property is subtle
4. **Multiple Solutions Exist:** Can reason about different data structure choices
5. **Real-world Application:** Streaming statistics, monitoring systems, percentile tracking

### Key Concepts Tested
- Heap data structure (both min and max heaps)
- Streaming algorithms and online processing
- Data structure invariant design and maintenance
- Balanced tree concepts (if using BST approach)
- Comparison of multiple data structure choices
- Understanding median property and how to maintain it efficiently

### Differentiation Between Solutions
- **Mediocre:** Sort on every findMedian call (O(n log n) per query)
- **Good:** Binary search insertion or single heap with inefficient median finding
- **Excellent:** Two-heap solution with perfect balance maintenance, clean abstraction, handles edge cases (empty structure, single element, even/odd count transitions), can discuss alternative approaches and their tradeoffs

---

## Summary

These 8 problems provide comprehensive coverage of fundamental computer science concepts:

1. **LRU Cache** - Combines hash maps and linked lists
2. **Merge K Sorted Lists** - Priority queues and merging algorithms
3. **Word Ladder** - BFS and graph algorithms
4. **Serialize/Deserialize Tree** - Tree traversals and encoding design
5. **Meeting Rooms II** - Interval scheduling and greedy algorithms
6. **Longest Increasing Subsequence** - Dynamic programming and optimization
7. **Search Autocomplete** - Trie data structure and ranking systems
8. **Find Median from Stream** - Heaps and streaming algorithms

Each problem:
- Has clear correctness criteria
- Allows for multiple solution approaches
- Has an obvious mediocre solution and a non-obvious excellent solution
- Tests both implementation skill and algorithmic insight
- Has real-world applications
- Includes interesting edge cases

These problems will effectively differentiate between candidates who:
- Memorize solutions vs. understand underlying principles
- Can implement correct code vs. can optimize for performance
- Think procedurally vs. think algorithmically
- Recognize patterns vs. solve novel variations
