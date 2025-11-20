# Problem 4: Serialize and Deserialize Binary Tree

## Problem Statement
Design an algorithm to serialize a binary tree to a string and deserialize it back to the tree structure.

## Approach
Use preorder traversal (root, left, right) with null markers:
- **Serialization**: Traverse tree in preorder, use '#' for null nodes, separate values with commas
- **Deserialization**: Parse string and reconstruct tree using same preorder pattern
- Use iterator for clean deserialization logic

## Implementation Details
- Preorder traversal ensures we can reconstruct tree structure unambiguously
- Null markers '#' indicate where branches end
- String format: "1,2,#,#,3,4,#,#,5,#,#" represents tree structure completely
- Iterator pattern makes deserialization clean - consumes values in order

## Why Preorder?
- Natural recursive structure
- Parent always comes before children, making reconstruction straightforward
- Other traversals (inorder, postorder, level-order) also work but require different reconstruction logic

## Alternative Approaches
- Level-order (BFS): More intuitive for some, requires queue during deserialization
- Postorder: Works but reconstruction is less intuitive
- JSON format: More readable but verbose

## Complexity
- Time: O(n) for both serialize and deserialize (visit each node once)
- Space: O(n) for the output string and recursion stack (O(h) for balanced tree)

## Test Results
All test cases passed:
- Standard binary trees
- Empty tree
- Single node
- Skewed trees (left and right)
- Complete binary trees
- Negative and large values
