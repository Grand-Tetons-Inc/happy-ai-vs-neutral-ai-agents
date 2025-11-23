"""
Serialize and Deserialize Binary Tree - Encoding Trees as Strings!
===================================================================

Design algorithms to convert binary trees to strings and back.
Multiple elegant approaches showcasing different traversal strategies!

Author: Agent A1 (Happy Coding Expert)
"""

from collections import deque
from typing import Optional, List


class TreeNode:
    """Binary tree node definition."""

    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({self.val})"


class CodecPreorder:
    """
    Serialize/Deserialize using pre-order traversal (DFS).

    This approach uses pre-order traversal (root, left, right) with
    'null' markers for None nodes. It's elegant and recursive!

    Example: Tree [1,2,3,null,null,4,5]
    Serialized: "1,2,null,null,3,4,null,null,5,null,null"
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Serialize tree to string using pre-order traversal.

        Time: O(n) - visit each node once
        Space: O(h) - recursion stack height h

        Args:
            root: Root of binary tree

        Returns:
            String representation of the tree
        """
        def dfs(node):
            if not node:
                return "null"
            # Pre-order: root, left, right
            return f"{node.val},{dfs(node.left)},{dfs(node.right)}"

        return dfs(root)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Deserialize string back to tree using pre-order traversal.

        Time: O(n) - process each value once
        Space: O(h) - recursion stack

        Args:
            data: String representation from serialize()

        Returns:
            Root of reconstructed binary tree
        """
        def dfs(values):
            val = next(values)
            if val == "null":
                return None

            # Pre-order: create root, then left, then right
            node = TreeNode(int(val))
            node.left = dfs(values)
            node.right = dfs(values)
            return node

        values = iter(data.split(','))
        return dfs(values)


class CodecLevelOrder:
    """
    Serialize/Deserialize using level-order traversal (BFS).

    This approach uses BFS to serialize level by level. It's intuitive
    and matches how we typically visualize trees!

    Example: Tree [1,2,3,null,null,4,5]
    Serialized: "1,2,3,null,null,4,5,null,null"
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Serialize tree using level-order traversal (BFS).

        Time: O(n)
        Space: O(n) for queue

        Args:
            root: Root of binary tree

        Returns:
            String representation of the tree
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

        return ",".join(result)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Deserialize string back to tree using level-order.

        Time: O(n)
        Space: O(n) for queue

        Args:
            data: String representation from serialize()

        Returns:
            Root of reconstructed binary tree
        """
        if data == "null":
            return None

        values = data.split(',')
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


class CodecCompact:
    """
    Compact serialization using parentheses notation.

    This approach uses a compact format like: "1(2)(3(4)(5))"
    Empty nodes are represented by empty parentheses.

    More human-readable and space-efficient!
    """

    def serialize(self, root: Optional[TreeNode]) -> str:
        """
        Serialize tree using compact parentheses notation.

        Example: Tree with root 1, left 2, right 3 becomes "1(2)(3)"

        Time: O(n)
        Space: O(h)

        Args:
            root: Root of binary tree

        Returns:
            Compact string representation
        """
        if not root:
            return ""

        result = str(root.val)

        # Only add parentheses if we have children
        if root.left or root.right:
            result += f"({self.serialize(root.left)})"

        if root.right:
            result += f"({self.serialize(root.right)})"

        return result

    def deserialize(self, data: str) -> Optional[TreeNode]:
        """
        Deserialize compact notation back to tree.

        Time: O(n)
        Space: O(h)

        Args:
            data: Compact string from serialize()

        Returns:
            Root of reconstructed binary tree
        """
        if not data:
            return None

        def parse(s, start):
            """Parse tree from string starting at index start."""
            if start >= len(s):
                return None, start

            # Parse value (could be negative or multi-digit)
            end = start
            if s[end] == '-':
                end += 1
            while end < len(s) and s[end].isdigit():
                end += 1

            if end == start:
                return None, start

            val = int(s[start:end])
            node = TreeNode(val)

            # Parse left child if present
            if end < len(s) and s[end] == '(':
                close = find_matching_paren(s, end)
                if close > end + 1:  # Non-empty
                    node.left, _ = parse(s, end + 1)
                end = close + 1

            # Parse right child if present
            if end < len(s) and s[end] == '(':
                close = find_matching_paren(s, end)
                if close > end + 1:  # Non-empty
                    node.right, _ = parse(s, end + 1)
                end = close + 1

            return node, end

        def find_matching_paren(s, start):
            """Find the matching closing parenthesis."""
            count = 1
            i = start + 1
            while i < len(s) and count > 0:
                if s[i] == '(':
                    count += 1
                elif s[i] == ')':
                    count -= 1
                i += 1
            return i - 1

        root, _ = parse(data, 0)
        return root


# ============================================================================
# HELPER FUNCTIONS FOR TESTING
# ============================================================================

def build_tree_from_list(values: List[Optional[int]]) -> Optional[TreeNode]:
    """
    Build binary tree from level-order list representation.

    Args:
        values: List where None represents missing nodes

    Returns:
        Root of constructed tree
    """
    if not values or values[0] is None:
        return None

    root = TreeNode(values[0])
    queue = deque([root])
    i = 1

    while queue and i < len(values):
        node = queue.popleft()

        # Left child
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1

        # Right child
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1

    return root


def tree_to_list(root: Optional[TreeNode]) -> List[Optional[int]]:
    """
    Convert tree to level-order list representation.

    Args:
        root: Root of binary tree

    Returns:
        List representation of tree
    """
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


def trees_equal(t1: Optional[TreeNode], t2: Optional[TreeNode]) -> bool:
    """Check if two trees are structurally identical."""
    if not t1 and not t2:
        return True
    if not t1 or not t2:
        return False
    return (t1.val == t2.val and
            trees_equal(t1.left, t2.left) and
            trees_equal(t1.right, t2.right))


# ============================================================================
# COMPREHENSIVE TEST SUITE
# ============================================================================

def test_simple_tree():
    """Test with simple balanced tree."""
    tree_list = [1, 2, 3, 4, 5]
    root = build_tree_from_list(tree_list)

    # Test all three codecs
    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Simple tree test passed!")


def test_empty_tree():
    """Test with empty tree."""
    root = None

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert deserialized is None, f"{name} codec failed on empty tree"

    print("✓ Empty tree test passed!")


def test_single_node():
    """Test with single node."""
    root = TreeNode(42)

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Single node test passed!")


def test_left_skewed_tree():
    """Test with left-skewed tree."""
    tree_list = [1, 2, None, 3, None, 4]
    root = build_tree_from_list(tree_list)

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Left-skewed tree test passed!")


def test_right_skewed_tree():
    """Test with right-skewed tree."""
    tree_list = [1, None, 2, None, 3, None, 4]
    root = build_tree_from_list(tree_list)

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Right-skewed tree test passed!")


def test_complete_tree():
    """Test with complete binary tree."""
    tree_list = [1, 2, 3, 4, 5, 6, 7]
    root = build_tree_from_list(tree_list)

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Complete tree test passed!")


def test_negative_values():
    """Test with negative values."""
    tree_list = [-10, -5, 5, None, None, 0, 10]
    root = build_tree_from_list(tree_list)

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Negative values test passed!")


def test_large_tree():
    """Test with larger tree."""
    # Create a tree with 15 nodes
    tree_list = list(range(1, 16))
    root = build_tree_from_list(tree_list)

    for name, codec in [("Preorder", CodecPreorder()),
                        ("LevelOrder", CodecLevelOrder()),
                        ("Compact", CodecCompact())]:
        serialized = codec.serialize(root)
        deserialized = codec.deserialize(serialized)
        assert trees_equal(root, deserialized), f"{name} codec failed"

    print("✓ Large tree test passed!")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "=" * 60)
    print("Running Serialize/Deserialize Binary Tree Test Suite")
    print("=" * 60 + "\n")

    test_simple_tree()
    test_empty_tree()
    test_single_node()
    test_left_skewed_tree()
    test_right_skewed_tree()
    test_complete_tree()
    test_negative_values()
    test_large_tree()

    print("\n" + "=" * 60)
    print("🎉 ALL TESTS PASSED! 🎉")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # Run the test suite
    run_all_tests()

    # Interactive demo
    print("\n" + "=" * 60)
    print("Interactive Demo")
    print("=" * 60 + "\n")

    # Create sample tree: [1,2,3,null,null,4,5]
    print("Creating sample tree: [1,2,3,null,null,4,5]")
    tree_list = [1, 2, 3, None, None, 4, 5]
    root = build_tree_from_list(tree_list)

    print("\nTree structure:")
    print("      1")
    print("     / \\")
    print("    2   3")
    print("       / \\")
    print("      4   5")
    print()

    # Demonstrate all three approaches
    print("=" * 60)
    print("Approach 1: Pre-order Traversal (DFS)")
    print("=" * 60)
    codec1 = CodecPreorder()
    ser1 = codec1.serialize(root)
    print(f"Serialized: {ser1}")
    deser1 = codec1.deserialize(ser1)
    print(f"Deserialized tree matches original: {trees_equal(root, deser1)}")

    print("\n" + "=" * 60)
    print("Approach 2: Level-order Traversal (BFS)")
    print("=" * 60)
    codec2 = CodecLevelOrder()
    ser2 = codec2.serialize(root)
    print(f"Serialized: {ser2}")
    deser2 = codec2.deserialize(ser2)
    print(f"Deserialized tree matches original: {trees_equal(root, deser2)}")

    print("\n" + "=" * 60)
    print("Approach 3: Compact Parentheses Notation")
    print("=" * 60)
    codec3 = CodecCompact()
    ser3 = codec3.serialize(root)
    print(f"Serialized: {ser3}")
    deser3 = codec3.deserialize(ser3)
    print(f"Deserialized tree matches original: {trees_equal(root, deser3)}")

    print("\n" + "=" * 60)
    print("All three approaches work beautifully! ✨")
    print("=" * 60)
