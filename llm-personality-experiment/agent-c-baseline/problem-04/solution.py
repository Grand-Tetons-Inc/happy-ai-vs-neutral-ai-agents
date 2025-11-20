"""
Serialize and Deserialize Binary Tree
Convert tree to string and back
"""

from collections import deque
from typing import Optional


class TreeNode:
    """Binary tree node"""
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Codec:
    """
    Codec for serializing and deserializing binary tree
    Uses preorder traversal with null markers
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Serialize tree to string using preorder traversal
        Time: O(n)
        Space: O(n)
        """
        if not root:
            return "null"

        result = []

        def preorder(node):
            if not node:
                result.append("null")
                return
            result.append(str(node.val))
            preorder(node.left)
            preorder(node.right)

        preorder(root)
        return ",".join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Deserialize string to tree
        Time: O(n)
        Space: O(n)
        """
        values = data.split(",")
        self.index = 0

        def build_tree():
            if self.index >= len(values) or values[self.index] == "null":
                self.index += 1
                return None

            node = TreeNode(int(values[self.index]))
            self.index += 1
            node.left = build_tree()
            node.right = build_tree()
            return node

        return build_tree()


class CodecBFS:
    """
    Alternative codec using level-order (BFS) traversal
    More intuitive representation
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Serialize using BFS (level-order)
        Time: O(n)
        Space: O(n)
        """
        if not root:
            return "null"

        result = []
        queue = deque([root])

        while queue:
            node = queue.popleft()
            if node:
                result.append(str(node.val))
                queue.append(node.left)
                queue.append(node.right)
            else:
                result.append("null")

        # Remove trailing nulls
        while result and result[-1] == "null":
            result.pop()

        return ",".join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Deserialize using BFS
        Time: O(n)
        Space: O(n)
        """
        if data == "null":
            return None

        values = data.split(",")
        root = TreeNode(int(values[0]))
        queue = deque([root])
        i = 1

        while queue and i < len(values):
            node = queue.popleft()

            # Process left child
            if i < len(values) and values[i] != "null":
                node.left = TreeNode(int(values[i]))
                queue.append(node.left)
            i += 1

            # Process right child
            if i < len(values) and values[i] != "null":
                node.right = TreeNode(int(values[i]))
                queue.append(node.right)
            i += 1

        return root


def tree_to_list_bfs(root: Optional[TreeNode]) -> list:
    """Helper to convert tree to list for comparison"""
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

    # Remove trailing None
    while result and result[-1] is None:
        result.pop()

    return result


def test_codec():
    """Test cases for tree serialization"""
    print("Test 1: Basic tree - Preorder codec")
    #       1
    #      / \
    #     2   3
    #        / \
    #       4   5
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.right.left = TreeNode(4)
    root.right.right = TreeNode(5)

    codec = Codec()
    serialized = codec.serialize(root)
    print(f"Serialized: {serialized}")
    deserialized = codec.deserialize(serialized)
    assert tree_to_list_bfs(deserialized) == [1, 2, 3, None, None, 4, 5]
    print("PASS")

    print("\nTest 2: Empty tree")
    codec = Codec()
    serialized = codec.serialize(None)
    assert serialized == "null"
    deserialized = codec.deserialize(serialized)
    assert deserialized is None
    print("PASS")

    print("\nTest 3: Single node")
    root = TreeNode(1)
    codec = Codec()
    serialized = codec.serialize(root)
    deserialized = codec.deserialize(serialized)
    assert tree_to_list_bfs(deserialized) == [1]
    print("PASS")

    print("\nTest 4: BFS codec")
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.right.left = TreeNode(4)
    root.right.right = TreeNode(5)

    codec_bfs = CodecBFS()
    serialized = codec_bfs.serialize(root)
    print(f"Serialized (BFS): {serialized}")
    deserialized = codec_bfs.deserialize(serialized)
    assert tree_to_list_bfs(deserialized) == [1, 2, 3, None, None, 4, 5]
    print("PASS")

    print("\nTest 5: Complex tree with nulls")
    #       1
    #      / \
    #     2   3
    #    /     \
    #   4       5
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.left.left = TreeNode(4)
    root.right.right = TreeNode(5)

    codec = Codec()
    serialized = codec.serialize(root)
    deserialized = codec.deserialize(serialized)
    original_list = tree_to_list_bfs(root)
    deserialized_list = tree_to_list_bfs(deserialized)
    assert original_list == deserialized_list
    print("PASS")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_codec()
