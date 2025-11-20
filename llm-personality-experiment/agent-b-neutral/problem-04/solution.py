"""
Serialize and Deserialize Binary Tree
Time: O(n) for both operations where n is number of nodes
Space: O(n) for string representation and recursion stack
"""

from typing import Optional
from collections import deque


class TreeNode:
    """Binary tree node"""
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Codec:
    """
    Codec for serializing and deserializing binary trees.
    Uses preorder traversal with null markers.
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Encodes a tree to a single string using preorder traversal.
        Uses '#' to represent null nodes.
        """
        result = []

        def preorder(node: Optional[TreeNode]):
            if not node:
                result.append('#')
                return
            result.append(str(node.val))
            preorder(node.left)
            preorder(node.right)

        preorder(root)
        return ','.join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Decodes string back to tree structure.
        Uses iterator to track position in preorder sequence.
        """
        values = iter(data.split(','))

        def build() -> Optional[TreeNode]:
            val = next(values)
            if val == '#':
                return None

            node = TreeNode(int(val))
            node.left = build()
            node.right = build()
            return node

        return build()


class CodecLevelOrder:
    """
    Alternative codec using level-order (BFS) traversal.
    More intuitive representation.
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """Serialize using level-order traversal"""
        if not root:
            return ''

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

        # Remove trailing null markers
        while result and result[-1] == '#':
            result.pop()

        return ','.join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """Deserialize from level-order format"""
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


def tree_to_list(root: Optional[TreeNode]) -> list:
    """Helper: Convert tree to level-order list for verification"""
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

    # Remove trailing None values
    while result and result[-1] is None:
        result.pop()

    return result


def test_codec():
    """Test cases for tree serialization"""
    codec = Codec()
    codec_level = CodecLevelOrder()

    print("Test 1: Complete binary tree")
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.right.left = TreeNode(4)
    root.right.right = TreeNode(5)

    serialized = codec.serialize(root)
    print(f"  Preorder serialization: {serialized}")
    deserialized = codec.deserialize(serialized)
    assert tree_to_list(root) == tree_to_list(deserialized)
    print("✓ Test 1 passed (preorder)")

    serialized_level = codec_level.serialize(root)
    print(f"  Level-order serialization: {serialized_level}")
    deserialized_level = codec_level.deserialize(serialized_level)
    assert tree_to_list(root) == tree_to_list(deserialized_level)
    print("✓ Test 1 passed (level-order)")

    print("\nTest 2: Empty tree")
    root = None
    serialized = codec.serialize(root)
    deserialized = codec.deserialize(serialized)
    assert tree_to_list(root) == tree_to_list(deserialized)
    print("✓ Test 2 passed")

    print("\nTest 3: Single node")
    root = TreeNode(1)
    serialized = codec.serialize(root)
    deserialized = codec.deserialize(serialized)
    assert tree_to_list(root) == tree_to_list(deserialized)
    print("✓ Test 3 passed")

    print("\nTest 4: Left-skewed tree")
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    serialized = codec.serialize(root)
    deserialized = codec.deserialize(serialized)
    assert tree_to_list(root) == tree_to_list(deserialized)
    print("✓ Test 4 passed")

    print("\nTest 5: Right-skewed tree")
    root = TreeNode(1)
    root.right = TreeNode(2)
    root.right.right = TreeNode(3)
    serialized = codec.serialize(root)
    deserialized = codec.deserialize(serialized)
    assert tree_to_list(root) == tree_to_list(deserialized)
    print("✓ Test 5 passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_codec()
