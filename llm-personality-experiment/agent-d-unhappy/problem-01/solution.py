"""
LRU Cache Implementation
O(1) get and put operations using hash map + doubly linked list
"""

class Node:
    """Doubly linked list node"""
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    """
    LRU Cache with O(1) operations
    Uses hash map for O(1) access and doubly linked list for O(1) eviction
    """

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # key -> Node
        # Dummy head and tail for easier operations
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node):
        """Remove node from linked list"""
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node: Node):
        """Add node right after head (most recently used)"""
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        """Get value by key, move to front (most recently used)"""
        if key not in self.cache:
            return -1

        node = self.cache[key]
        # Move to front
        self._remove(node)
        self._add_to_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        """Put key-value pair, evict LRU if capacity exceeded"""
        if key in self.cache:
            # Update existing key
            node = self.cache[key]
            node.value = value
            self._remove(node)
            self._add_to_front(node)
        else:
            # New key
            if len(self.cache) >= self.capacity:
                # Evict LRU (node before tail)
                lru = self.tail.prev
                self._remove(lru)
                del self.cache[lru.key]

            # Add new node
            new_node = Node(key, value)
            self.cache[key] = new_node
            self._add_to_front(new_node)


def test_lru_cache():
    """Test cases for LRU Cache"""
    print("Testing LRU Cache...")

    # Test 1: Basic operations
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == 1, "Failed: get(1) should return 1"
    cache.put(3, 3)  # Evicts key 2
    assert cache.get(2) == -1, "Failed: get(2) should return -1 (evicted)"
    cache.put(4, 4)  # Evicts key 1
    assert cache.get(1) == -1, "Failed: get(1) should return -1 (evicted)"
    assert cache.get(3) == 3, "Failed: get(3) should return 3"
    assert cache.get(4) == 4, "Failed: get(4) should return 4"
    print("✓ Test 1 passed: Basic operations")

    # Test 2: Update existing key
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(1, 10)  # Update key 1
    assert cache.get(1) == 10, "Failed: get(1) should return 10"
    cache.put(3, 3)  # Should evict key 2, not key 1
    assert cache.get(2) == -1, "Failed: get(2) should be evicted"
    assert cache.get(1) == 10, "Failed: get(1) should still be 10"
    print("✓ Test 2 passed: Update existing key")

    # Test 3: Single capacity
    cache = LRUCache(1)
    cache.put(1, 1)
    assert cache.get(1) == 1, "Failed: single capacity get"
    cache.put(2, 2)
    assert cache.get(1) == -1, "Failed: key 1 should be evicted"
    assert cache.get(2) == 2, "Failed: key 2 should exist"
    print("✓ Test 3 passed: Single capacity")

    # Test 4: Access pattern affects eviction
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.get(1)  # Access 1, making it more recent than 2
    cache.put(3, 3)  # Should evict 2, not 1
    assert cache.get(2) == -1, "Failed: key 2 should be evicted"
    assert cache.get(1) == 1, "Failed: key 1 should still exist"
    print("✓ Test 4 passed: Access pattern affects eviction")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_lru_cache()
