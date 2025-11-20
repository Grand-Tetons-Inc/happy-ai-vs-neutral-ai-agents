"""
Serialize and Deserialize Binary Tree
Using preorder traversal with null markers
"""

from typing import Optional


class TreeNode:
    """Binary tree node"""
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Codec:
    """Encodes and decodes binary tree to/from string"""

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Serialize tree to string using preorder traversal
        Null nodes represented as '#'
        Values separated by commas
        """
        def preorder(node):
            if not node:
                return ['#']
            # Preorder: root, left, right
            return [str(node.val)] + preorder(node.left) + preorder(node.right)

        return ','.join(preorder(root))

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Deserialize string back to tree
        """
        def build_tree(values):
            val = next(values)
            if val == '#':
                return None

            node = TreeNode(int(val))
            node.left = build_tree(values)
            node.right = build_tree(values)
            return node

        values = iter(data.split(','))
        return build_tree(values)


def tree_to_list_bfs(root: Optional[TreeNode]) -> list:
    """Helper: Convert tree to list using BFS (for verification)"""
    if not root:
        return []

    result = []
    queue = [root]

    while queue:
        node = queue.pop(0)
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


def list_to_tree_bfs(values: list) -> Optional[TreeNode]:
    """Helper: Build tree from list (BFS style)"""
    if not values:
        return None

    root = TreeNode(values[0])
    queue = [root]
    i = 1

    while queue and i < len(values):
        node = queue.pop(0)

        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1

        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1

    return root


def test_serialize_deserialize():
    """Test cases for tree serialization"""
    print("Testing Serialize and Deserialize Binary Tree...")
    codec = Codec()

    # Test 1: Standard binary tree
    #       1
    #      / \
    #     2   3
    #        / \
    #       4   5
    tree = list_to_tree_bfs([1, 2, 3, None, None, 4, 5])
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [1, 2, 3, None, None, 4, 5], f"Failed: Test 1, got {result}"
    print(f"✓ Test 1 passed: Standard tree")
    print(f"  Serialized: {serialized}")

    # Test 2: Empty tree
    tree = None
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    assert deserialized is None, "Failed: Empty tree"
    print("✓ Test 2 passed: Empty tree")

    # Test 3: Single node
    tree = TreeNode(1)
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [1], "Failed: Single node"
    print("✓ Test 3 passed: Single node")

    # Test 4: Left-skewed tree
    #     1
    #    /
    #   2
    #  /
    # 3
    tree = list_to_tree_bfs([1, 2, None, 3])
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [1, 2, None, 3], f"Failed: Left-skewed tree, got {result}"
    print("✓ Test 4 passed: Left-skewed tree")

    # Test 5: Right-skewed tree
    # 1
    #  \
    #   2
    #    \
    #     3
    tree = list_to_tree_bfs([1, None, 2, None, 3])
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [1, None, 2, None, 3], f"Failed: Right-skewed tree, got {result}"
    print("✓ Test 5 passed: Right-skewed tree")

    # Test 6: Complete binary tree
    #        1
    #      /   \
    #     2     3
    #    / \   / \
    #   4   5 6   7
    tree = list_to_tree_bfs([1, 2, 3, 4, 5, 6, 7])
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [1, 2, 3, 4, 5, 6, 7], f"Failed: Complete tree, got {result}"
    print("✓ Test 6 passed: Complete binary tree")

    # Test 7: Tree with negative values
    tree = list_to_tree_bfs([-1, -2, -3])
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [-1, -2, -3], f"Failed: Negative values, got {result}"
    print("✓ Test 7 passed: Negative values")

    # Test 8: Large values
    tree = list_to_tree_bfs([1000, 2000, 3000])
    serialized = codec.serialize(tree)
    deserialized = codec.deserialize(serialized)
    result = tree_to_list_bfs(deserialized)
    assert result == [1000, 2000, 3000], f"Failed: Large values, got {result}"
    print("✓ Test 8 passed: Large values")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_serialize_deserialize()
