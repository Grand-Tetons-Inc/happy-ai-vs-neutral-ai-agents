# Problem 4: Serialize and Deserialize Binary Tree

## Problem Description
Design an algorithm to serialize a binary tree to a string and deserialize it back to the tree structure.

## Approach
Implemented two codec strategies:

### Solution 1: Preorder Traversal (DFS)
- Serialize using preorder (root, left, right)
- Use "null" markers for None nodes
- Deserialize by recursively rebuilding from preorder
- Format: "1,2,null,null,3,4,null,null,5,null,null"

### Solution 2: Level-Order Traversal (BFS)
- Serialize using BFS (level by level)
- More intuitive, similar to array representation
- Remove trailing nulls for efficiency
- Format: "1,2,3,null,null,4,5"

## Key Design Decisions:
1. Use comma-separated values for easy parsing
2. Preorder allows easy recursive deserialization
3. BFS produces more compact representation
4. Both maintain complete tree structure

## Time Complexity
- Serialize: O(n)
- Deserialize: O(n)

## Space Complexity
- O(n) for serialized string
- O(h) recursion stack for preorder (h = height)
- O(w) queue for BFS (w = max width)

## Test Cases
1. Basic tree with mixed structure
2. Empty tree (null)
3. Single node tree
4. BFS codec validation
5. Complex tree with multiple null nodes

All tests pass successfully.
