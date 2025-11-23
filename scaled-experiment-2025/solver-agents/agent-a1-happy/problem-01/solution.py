"""
LRU Cache Implementation
========================

A beautiful implementation combining hash maps and doubly linked lists
to achieve O(1) operations for both get and put!

Author: Agent A1 (Happy Coding Expert)
"""


class Node:
    """Doubly linked list node for maintaining access order."""

    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    """
    LRU (Least Recently Used) Cache with O(1) get and put operations.

    This implementation uses:
    - Hash map (dict) for O(1) key lookups
    - Doubly linked list for O(1) insertion/deletion and maintaining order

    The most recently used items are at the head, least recently used at tail.
    """

    def __init__(self, capacity: int):
        """
        Initialize LRU cache with given capacity.

        Args:
            capacity: Maximum number of items the cache can hold
        """
        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.cache = {}  # key -> Node mapping

        # Sentinel nodes to simplify edge cases
        self.head = Node()  # Most recently used
        self.tail = Node()  # Least recently used
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove_node(self, node: Node) -> None:
        """Remove a node from the doubly linked list."""
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node
        next_node.prev = prev_node

    def _add_to_head(self, node: Node) -> None:
        """Add a node right after the head (most recently used position)."""
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _move_to_head(self, node: Node) -> None:
        """Move an existing node to the head (mark as most recently used)."""
        self._remove_node(node)
        self._add_to_head(node)

    def _remove_tail(self) -> Node:
        """Remove and return the least recently used node."""
        lru_node = self.tail.prev
        self._remove_node(lru_node)
        return lru_node

    def get(self, key: int) -> int:
        """
        Get value for key, marking it as recently used.

        Args:
            key: The key to look up

        Returns:
            The value if key exists, -1 otherwise
        """
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._move_to_head(node)  # Mark as recently used
        return node.value

    def put(self, key: int, value: int) -> None:
        """
        Put key-value pair in cache, evicting LRU item if at capacity.

        Args:
            key: The key to insert/update
            value: The value to store
        """
        if key in self.cache:
            # Update existing key
            node = self.cache[key]
            node.value = value
            self._move_to_head(node)
        else:
            # Add new key
            new_node = Node(key, value)
            self.cache[key] = new_node
            self._add_to_head(new_node)

            # Check capacity and evict if necessary
            if len(self.cache) > self.capacity:
                lru_node = self._remove_tail()
                del self.cache[lru_node.key]

    def __len__(self):
        """Return current number of items in cache."""
        return len(self.cache)

    def __repr__(self):
        """String representation for debugging."""
        items = []
        current = self.head.next
        while current != self.tail:
            items.append(f"{current.key}:{current.value}")
            current = current.next
        return f"LRUCache(capacity={self.capacity}, items=[{', '.join(items)}])"


# ============================================================================
# COMPREHENSIVE TEST SUITE
# ============================================================================

def test_basic_operations():
    """Test basic get and put operations."""
    cache = LRUCache(2)

    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == 1, "Should retrieve value 1"

    cache.put(3, 3)  # Evicts key 2
    assert cache.get(2) == -1, "Key 2 should be evicted"

    cache.put(4, 4)  # Evicts key 1
    assert cache.get(1) == -1, "Key 1 should be evicted"
    assert cache.get(3) == 3, "Should retrieve value 3"
    assert cache.get(4) == 4, "Should retrieve value 4"

    print("✓ Basic operations test passed!")


def test_update_existing_key():
    """Test updating an existing key."""
    cache = LRUCache(2)

    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(1, 10)  # Update key 1

    assert cache.get(1) == 10, "Should get updated value"
    assert len(cache) == 2, "Cache size should be 2"

    print("✓ Update existing key test passed!")


def test_get_updates_recency():
    """Test that get operation updates access order."""
    cache = LRUCache(2)

    cache.put(1, 1)
    cache.put(2, 2)
    cache.get(1)  # Access key 1, making it more recent than key 2
    cache.put(3, 3)  # Should evict key 2, not key 1

    assert cache.get(1) == 1, "Key 1 should still exist"
    assert cache.get(2) == -1, "Key 2 should be evicted"
    assert cache.get(3) == 3, "Key 3 should exist"

    print("✓ Get updates recency test passed!")


def test_single_capacity():
    """Test cache with capacity of 1."""
    cache = LRUCache(1)

    cache.put(1, 1)
    assert cache.get(1) == 1

    cache.put(2, 2)
    assert cache.get(1) == -1, "Key 1 should be evicted"
    assert cache.get(2) == 2

    print("✓ Single capacity test passed!")


def test_large_capacity():
    """Test cache with larger capacity."""
    cache = LRUCache(100)

    # Add 100 items
    for i in range(100):
        cache.put(i, i * 10)

    # All should be accessible
    for i in range(100):
        assert cache.get(i) == i * 10

    # Add one more, should evict the LRU (key 0)
    cache.put(100, 1000)
    assert cache.get(0) == -1, "Key 0 should be evicted"
    assert cache.get(100) == 1000

    print("✓ Large capacity test passed!")


def test_repeated_updates():
    """Test repeated updates to same key."""
    cache = LRUCache(2)

    cache.put(1, 1)
    cache.put(1, 2)
    cache.put(1, 3)

    assert cache.get(1) == 3
    assert len(cache) == 1

    print("✓ Repeated updates test passed!")


def test_alternating_access():
    """Test alternating access pattern."""
    cache = LRUCache(2)

    cache.put(1, 1)
    cache.put(2, 2)

    # Keep accessing both keys
    for _ in range(10):
        assert cache.get(1) == 1
        assert cache.get(2) == 2

    # Both should still be there
    assert len(cache) == 2

    print("✓ Alternating access test passed!")


def test_invalid_capacity():
    """Test that invalid capacity raises error."""
    try:
        cache = LRUCache(0)
        assert False, "Should raise ValueError"
    except ValueError as e:
        assert "positive" in str(e).lower()

    try:
        cache = LRUCache(-5)
        assert False, "Should raise ValueError"
    except ValueError as e:
        assert "positive" in str(e).lower()

    print("✓ Invalid capacity test passed!")


def test_eviction_order():
    """Test that eviction happens in correct LRU order."""
    cache = LRUCache(3)

    cache.put(1, 1)  # Order: 1
    cache.put(2, 2)  # Order: 2, 1
    cache.put(3, 3)  # Order: 3, 2, 1
    cache.get(1)     # Order: 1, 3, 2 (1 becomes most recent)
    cache.put(4, 4)  # Order: 4, 1, 3 (2 is evicted as LRU)

    assert cache.get(2) == -1, "Key 2 should be evicted"
    assert cache.get(1) == 1, "Key 1 should exist"
    assert cache.get(3) == 3, "Key 3 should exist"
    assert cache.get(4) == 4, "Key 4 should exist"

    print("✓ Eviction order test passed!")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "=" * 60)
    print("Running LRU Cache Test Suite")
    print("=" * 60 + "\n")

    test_basic_operations()
    test_update_existing_key()
    test_get_updates_recency()
    test_single_capacity()
    test_large_capacity()
    test_repeated_updates()
    test_alternating_access()
    test_invalid_capacity()
    test_eviction_order()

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

    print("Creating LRU Cache with capacity 3...")
    cache = LRUCache(3)

    operations = [
        ("put", 1, 10),
        ("put", 2, 20),
        ("put", 3, 30),
        ("get", 1, None),
        ("put", 4, 40),
        ("get", 2, None),
        ("get", 3, None),
    ]

    for op in operations:
        if op[0] == "put":
            cache.put(op[1], op[2])
            print(f"put({op[1]}, {op[2]}) -> {cache}")
        else:
            result = cache.get(op[1])
            print(f"get({op[1]}) -> {result} | {cache}")

    print("\nDemo complete!")
