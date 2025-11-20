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
    LRU Cache with O(1) get and put operations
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

    def _remove(self, node: Node) -> None:
        """Remove node from linked list"""
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node
        next_node.prev = prev_node

    def _add_to_head(self, node: Node) -> None:
        """Add node right after head (most recently used position)"""
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _move_to_head(self, node: Node) -> None:
        """Move existing node to head (mark as recently used)"""
        self._remove(node)
        self._add_to_head(node)

    def _pop_tail(self) -> Node:
        """Remove and return least recently used node"""
        lru_node = self.tail.prev
        self._remove(lru_node)
        return lru_node

    def get(self, key: int) -> int:
        """
        Get value for key, return -1 if not found
        O(1) time complexity
        """
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._move_to_head(node)  # Mark as recently used
        return node.value

    def put(self, key: int, value: int) -> None:
        """
        Put key-value pair into cache
        O(1) time complexity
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

            if len(self.cache) > self.capacity:
                # Evict LRU item
                lru_node = self._pop_tail()
                del self.cache[lru_node.key]


def test_lru_cache():
    """Test cases for LRU Cache"""
    print("Test 1: Basic operations")
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == 1, "Should get 1"
    cache.put(3, 3)  # Evicts key 2
    assert cache.get(2) == -1, "Key 2 should be evicted"
    cache.put(4, 4)  # Evicts key 1
    assert cache.get(1) == -1, "Key 1 should be evicted"
    assert cache.get(3) == 3, "Should get 3"
    assert cache.get(4) == 4, "Should get 4"
    print("PASS")

    print("\nTest 2: Update existing key")
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(1, 10)  # Update key 1
    assert cache.get(1) == 10, "Should get updated value"
    cache.put(3, 3)  # Should evict key 2, not key 1
    assert cache.get(2) == -1, "Key 2 should be evicted"
    assert cache.get(1) == 10, "Key 1 should still exist"
    print("PASS")

    print("\nTest 3: Single capacity")
    cache = LRUCache(1)
    cache.put(1, 1)
    assert cache.get(1) == 1
    cache.put(2, 2)
    assert cache.get(1) == -1
    assert cache.get(2) == 2
    print("PASS")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_lru_cache()
