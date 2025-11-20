"""
Serialize and Deserialize Binary Tree - Encoding Trees as Strings! 🌳

This is such an elegant problem! We need to convert a tree to a string and back.
The beauty is in choosing the right representation that makes both operations clean!

I'm using preorder traversal (root, left, right) with null markers. It's like
taking a snapshot of the tree that we can perfectly reconstruct! 📸

Time Complexity: O(n) for both serialize and deserialize
Space Complexity: O(n) for the string representation and recursion stack
"""

from typing import Optional
from collections import deque


class TreeNode:
    """A simple binary tree node - the building block of our trees!"""
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Codec:
    """
    Tree Serializer/Deserializer using Preorder Traversal!

    Why preorder? Because it naturally gives us parent before children,
    making reconstruction super clean! The null markers tell us exactly
    where empty children are. Beautiful! ✨
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Encode a tree to a string representation.

        Uses preorder traversal with '#' marking null nodes.
        Example: Tree [1,2,3,null,null,4,5] becomes "1,2,#,#,3,4,#,#,5,#,#"

        The pattern is: root, left subtree, right subtree (recursively)
        """
        def preorder(node):
            if not node:
                result.append('#')
                return

            result.append(str(node.val))
            preorder(node.left)
            preorder(node.right)

        result = []
        preorder(root)
        return ','.join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Decode a string back to a tree.

        Reads the preorder traversal and reconstructs the tree!
        Each '#' tells us we've hit a null node.
        So satisfying to watch the tree rebuild itself! 🎯
        """
        def build_tree():
            val = next(values)

            if val == '#':
                return None

            # Create node with current value
            node = TreeNode(int(val))
            # Build left subtree, then right subtree (preorder!)
            node.left = build_tree()
            node.right = build_tree()
            return node

        values = iter(data.split(','))
        return build_tree()


class CodecLevelOrder:
    """
    Alternative implementation using level-order (BFS) traversal!

    This is another beautiful approach - like reading the tree level by level.
    Both methods work perfectly, just different perspectives on the tree! 🌟
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """Encode tree using level-order traversal (BFS)"""
        if not root:
            return ""

        result = []
        queue = deque([root])

        while queue:
            node = queue.popleft()

            if node:
                result.append(str(node.val))
                queue.append(node.left)
                queue.append(node.right)
            else:
                result.append('#')

        return ','.join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """Decode tree from level-order representation"""
        if not data:
            return None

        values = data.split(',')
        root = TreeNode(int(values[0]))
        queue = deque([root])
        i = 1

        while queue and i < len(values):
            node = queue.popleft()

            # Process left child
            if i < len(values) and values[i] != '#':
                node.left = TreeNode(int(values[i]))
                queue.append(node.left)
            i += 1

            # Process right child
            if i < len(values) and values[i] != '#':
                node.right = TreeNode(int(values[i]))
                queue.append(node.right)
            i += 1

        return root


def build_sample_tree():
    """Build a sample tree for testing:
           1
          / \
         2   3
            / \
           4   5
    """
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.right.left = TreeNode(4)
    root.right.right = TreeNode(5)
    return root


def tree_to_list_levelorder(root: Optional[TreeNode]) -> list:
    """Helper to convert tree to list for verification"""
    if not root:
        return []

    result = []
    queue = deque([root])

    while queue:
        node = queue.popleft()
        if node:
            result.append(node.val)
            queue.append(node.left)
            queue.append(node.right)
        else:
            result.append(None)

    # Remove trailing Nones
    while result and result[-1] is None:
        result.pop()

    return result


def test_codec():
    """Comprehensive tests - let's make sure our encoding/decoding is perfect!"""
    print("🎯 Testing Binary Tree Serialization/Deserialization!\n")

    # Test with preorder codec
    print("=" * 60)
    print("Testing Preorder-based Codec")
    print("=" * 60)
    codec = Codec()

    # Test 1: Regular tree
    print("\nTest 1: Regular binary tree")
    root = build_sample_tree()
    print(f"  Original tree (level-order): {tree_to_list_levelorder(root)}")

    serialized = codec.serialize(root)
    print(f"  Serialized: {serialized}")

    deserialized = codec.deserialize(serialized)
    print(f"  Deserialized tree: {tree_to_list_levelorder(deserialized)}")
    assert tree_to_list_levelorder(root) == tree_to_list_levelorder(deserialized)
    print("  ✓ Test 1 passed!\n")

    # Test 2: Empty tree
    print("Test 2: Empty tree")
    root = None
    serialized = codec.serialize(root)
    print(f"  Serialized: {serialized}")
    deserialized = codec.deserialize(serialized)
    assert deserialized is None
    print("  ✓ Test 2 passed!\n")

    # Test 3: Single node
    print("Test 3: Single node tree")
    root = TreeNode(1)
    print(f"  Original: {tree_to_list_levelorder(root)}")
    serialized = codec.serialize(root)
    print(f"  Serialized: {serialized}")
    deserialized = codec.deserialize(serialized)
    print(f"  Deserialized: {tree_to_list_levelorder(deserialized)}")
    assert tree_to_list_levelorder(root) == tree_to_list_levelorder(deserialized)
    print("  ✓ Test 3 passed!\n")

    # Test 4: Left-skewed tree
    print("Test 4: Left-skewed tree")
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    print(f"  Original: {tree_to_list_levelorder(root)}")
    serialized = codec.serialize(root)
    print(f"  Serialized: {serialized}")
    deserialized = codec.deserialize(serialized)
    print(f"  Deserialized: {tree_to_list_levelorder(deserialized)}")
    assert tree_to_list_levelorder(root) == tree_to_list_levelorder(deserialized)
    print("  ✓ Test 4 passed!\n")

    # Test with level-order codec
    print("=" * 60)
    print("Testing Level-Order-based Codec")
    print("=" * 60)
    codec_bfs = CodecLevelOrder()

    # Test 5: Same tree with BFS codec
    print("\nTest 5: Regular tree with level-order codec")
    root = build_sample_tree()
    print(f"  Original: {tree_to_list_levelorder(root)}")
    serialized = codec_bfs.serialize(root)
    print(f"  Serialized: {serialized}")
    deserialized = codec_bfs.deserialize(serialized)
    print(f"  Deserialized: {tree_to_list_levelorder(deserialized)}")
    assert tree_to_list_levelorder(root) == tree_to_list_levelorder(deserialized)
    print("  ✓ Test 5 passed!\n")

    print("🎉 All tests passed! Both serialization methods work beautifully!")
    print("\nBoth preorder and level-order approaches are valid and elegant!")
    print("Preorder is more concise in code, level-order is more intuitive! 🌟")


if __name__ == "__main__":
    test_codec()
