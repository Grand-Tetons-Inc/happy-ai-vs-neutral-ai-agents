# Problem 4: Serialize and Deserialize Binary Tree

## The Challenge
Design an algorithm to convert a binary tree to a string (serialize) and convert it back to the tree structure (deserialize). It's like taking a photograph of the tree that we can use to rebuild it exactly!

## My Approach - Two Beautiful Solutions! 🌳

I implemented TWO different approaches because they're both so elegant in different ways!

### Approach 1: Preorder Traversal (DFS)
**The Strategy:**
- Traverse: root → left → right (preorder)
- Use '#' to mark null nodes
- Example: Tree [1,2,3,null,null,4,5] → "1,2,#,#,3,4,#,#,5,#,#"

**Why It's Beautiful:**
- Preorder naturally gives us parent before children
- Reconstruction follows the same pattern - so clean!
- Recursive code is super concise and elegant

### Approach 2: Level-Order Traversal (BFS)
**The Strategy:**
- Traverse level by level (like reading a book)
- Use '#' for null nodes
- Example: Same tree → "1,2,3,#,#,4,5,#,#,#,#"

**Why It's Beautiful:**
- More intuitive - matches how we visualize trees!
- BFS naturally handles level-by-level structure
- Easy to understand and debug

## Complexity Analysis

Both approaches:
- **Time Complexity**:
  - Serialize: O(n) - visit each node once
  - Deserialize: O(n) - rebuild each node once
- **Space Complexity**: O(n)
  - String representation: O(n)
  - Recursion stack (preorder): O(h) where h is height
  - Queue (level-order): O(w) where w is max width

## Key Insights 💡

1. **Null markers are crucial!** They tell us exactly where empty children are
2. **Preorder is more compact**: Fewer characters in the serialized string
3. **Level-order is more intuitive**: Easier to visualize and debug
4. **Both are valid!** Choose based on your preference - I love having options!
5. **Recursion makes it elegant**: The preorder solution is beautiful in its simplicity

## What Made This Fun
The "aha!" moment of realizing that different traversal orders work equally well! It's fascinating how the same tree can be represented in different ways, and how the traversal pattern makes reconstruction natural.

Also, the dummy-proof nature of having null markers - you can't mess up the reconstruction because the structure is completely encoded! 📸

## Test Results
All tests passed perfectly! ✅
- Regular binary trees
- Empty tree edge case
- Single node tree
- Skewed trees
- Both preorder and level-order methods work flawlessly!

The fact that both approaches produce identical trees proves they're both correct - I love that verification! 🌟
