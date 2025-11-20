# Problem 4: Serialize and Deserialize Binary Tree

## Problem Description
Design an algorithm to serialize a binary tree to a string and deserialize it back to the tree structure.

## Approach
Implemented two solutions:

### Solution 1: Preorder Traversal
- Serialize using DFS preorder traversal
- Use '#' markers for null nodes
- Delimiter ',' between values
- Deserialize using iterator over values

### Solution 2: Level-Order Traversal
- Serialize using BFS level-order traversal
- More intuitive representation
- Matches common tree visualization

## Algorithm Details

### Preorder Serialization:
1. Visit root, append value
2. Recursively serialize left subtree
3. Recursively serialize right subtree
4. Use '#' for null nodes

### Preorder Deserialization:
1. Use iterator over comma-separated values
2. Build node from current value
3. Recursively build left subtree
4. Recursively build right subtree

### Level-Order:
- Uses queue for BFS
- Processes nodes level by level
- Maintains parent-child relationships

## Complexity
- Time: O(n) for both serialize and deserialize
- Space: O(n) for output string and recursion/queue

## Implementation Notes
- Preorder approach is more compact
- Level-order is more intuitive
- Both preserve complete tree structure
- Handle edge cases: empty tree, single node, skewed trees
