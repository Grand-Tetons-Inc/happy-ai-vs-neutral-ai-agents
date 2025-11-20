"""
LRU Cache Implementation
Time: O(1) for both get and put operations
Space: O(capacity)
"""

class Node:
    """Doubly linked list node for LRU cache"""
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None

class LRUCache:
    """
    LRU Cache with O(1) get and put operations.
    Uses combination of hash map and doubly linked list.
    """

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # key -> node
        # Dummy head and tail nodes
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node) -> None:
        """Remove node from linked list"""
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node
        next_node.prev = prev_node

    def _add_to_head(self, node: Node) -> None:
        """Add node right after head (most recently used)"""
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _move_to_head(self, node: Node) -> None:
        """Move existing node to head (mark as recently used)"""
        self._remove(node)
        self._add_to_head(node)

    def _remove_tail(self) -> Node:
        """Remove least recently used item"""
        lru_node = self.tail.prev
        self._remove(lru_node)
        return lru_node

    def get(self, key: int) -> int:
        """
        Get value from cache. Returns -1 if not found.
        Marks item as recently used.
        """
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._move_to_head(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        """
        Put key-value pair in cache.
        If key exists, update value and mark as recently used.
        If cache is full, evict least recently used item.
        """
        if key in self.cache:
            node = self.cache[key]
            node.value = value
            self._move_to_head(node)
        else:
            new_node = Node(key, value)
            self.cache[key] = new_node
            self._add_to_head(new_node)

            if len(self.cache) > self.capacity:
                lru_node = self._remove_tail()
                del self.cache[lru_node.key]


def test_lru_cache():
    """Test cases for LRU Cache"""
    print("Test 1: Basic operations")
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == 1, "Should return 1"
    cache.put(3, 3)  # evicts key 2
    assert cache.get(2) == -1, "Should return -1 (evicted)"
    cache.put(4, 4)  # evicts key 1
    assert cache.get(1) == -1, "Should return -1 (evicted)"
    assert cache.get(3) == 3, "Should return 3"
    assert cache.get(4) == 4, "Should return 4"
    print("✓ Test 1 passed")

    print("\nTest 2: Update existing key")
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(1, 10)  # Update key 1
    assert cache.get(1) == 10, "Should return updated value 10"
    cache.put(3, 3)  # Should evict key 2
    assert cache.get(2) == -1, "Should return -1 (evicted)"
    print("✓ Test 2 passed")

    print("\nTest 3: Capacity 1")
    cache = LRUCache(1)
    cache.put(1, 1)
    assert cache.get(1) == 1
    cache.put(2, 2)
    assert cache.get(1) == -1
    assert cache.get(2) == 2
    print("✓ Test 3 passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_lru_cache()
