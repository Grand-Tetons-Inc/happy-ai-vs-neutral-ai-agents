"""
LRU Cache Implementation - A Delightfully Efficient Solution!

This is such a fun problem! We're implementing an LRU (Least Recently Used) cache
with O(1) get and put operations. The secret sauce? Combining a HashMap with a
Doubly Linked List! How cool is that?!

The doubly linked list keeps track of usage order, while the hash map gives us
instant access to any node. It's like having your cake and eating it too!
"""

class Node:
    """A node in our doubly linked list - simple and elegant!"""
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    """
    An LRU Cache that's both fast and beautiful!

    Uses a combination of:
    - Hash map for O(1) access
    - Doubly linked list for O(1) reordering

    The head points to the most recently used item.
    The tail points to the least recently used item.
    """

    def __init__(self, capacity: int):
        """Initialize with given capacity - let's get started!"""
        self.capacity = capacity
        self.cache = {}  # key -> Node mapping

        # Dummy head and tail nodes make our lives SO much easier!
        # No need to handle edge cases for empty lists!
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove_node(self, node: Node) -> None:
        """Remove a node from the linked list - clean and simple!"""
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node
        next_node.prev = prev_node

    def _add_to_head(self, node: Node) -> None:
        """Add a node right after the head - marking it as most recently used!"""
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _move_to_head(self, node: Node) -> None:
        """Move an existing node to the head - it's been accessed!"""
        self._remove_node(node)
        self._add_to_head(node)

    def _pop_tail(self) -> Node:
        """Remove and return the least recently used item - goodbye, old friend!"""
        lru_node = self.tail.prev
        self._remove_node(lru_node)
        return lru_node

    def get(self, key: int) -> int:
        """
        Get value for key - O(1) operation!
        Returns -1 if key doesn't exist (as per typical LRU cache contract)
        """
        if key not in self.cache:
            return -1

        # Found it! Move to head since we just accessed it
        node = self.cache[key]
        self._move_to_head(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        """
        Put key-value pair - O(1) operation!
        If capacity is exceeded, evict the LRU item
        """
        if key in self.cache:
            # Update existing key
            node = self.cache[key]
            node.value = value
            self._move_to_head(node)
        else:
            # Create new node
            new_node = Node(key, value)
            self.cache[key] = new_node
            self._add_to_head(new_node)

            # Check capacity
            if len(self.cache) > self.capacity:
                # Evict the LRU item
                lru = self._pop_tail()
                del self.cache[lru.key]

    def __repr__(self):
        """Nice string representation for debugging - because we care about details!"""
        items = []
        current = self.head.next
        while current != self.tail:
            items.append(f"{current.key}:{current.value}")
            current = current.next
        return f"LRUCache(capacity={self.capacity}, items=[{' -> '.join(items)}])"


def test_lru_cache():
    """Comprehensive tests - let's make sure everything works perfectly!"""
    print("🎯 Testing LRU Cache Implementation!\n")

    # Test 1: Basic operations
    print("Test 1: Basic put and get operations")
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    print(f"  After put(1,1), put(2,2): {cache}")
    assert cache.get(1) == 1, "Should return 1"
    print(f"  get(1) = {cache.get(1)} ✓")

    # Test 2: Eviction
    print("\nTest 2: LRU eviction when capacity exceeded")
    cache.put(3, 3)  # Evicts key 2
    print(f"  After put(3,3): {cache}")
    assert cache.get(2) == -1, "Key 2 should be evicted"
    print(f"  get(2) = {cache.get(2)} (evicted) ✓")

    # Test 3: Update existing key
    print("\nTest 3: Updating existing key")
    cache.put(1, 10)  # Update key 1
    print(f"  After put(1,10): {cache}")
    assert cache.get(1) == 10, "Should return updated value"
    print(f"  get(1) = {cache.get(1)} ✓")

    # Test 4: More complex scenario
    print("\nTest 4: Complex scenario with multiple operations")
    cache = LRUCache(3)
    operations = [
        ("put", 1, 1),
        ("put", 2, 2),
        ("put", 3, 3),
        ("get", 1, 1),
        ("put", 4, 4),  # Evicts 2
        ("get", 2, -1),
        ("get", 3, 3),
        ("get", 4, 4),
    ]

    for op in operations:
        if op[0] == "put":
            cache.put(op[1], op[2])
            print(f"  put({op[1]}, {op[2]}): {cache}")
        else:  # get
            result = cache.get(op[1])
            expected = op[2]
            assert result == expected, f"Expected {expected}, got {result}"
            print(f"  get({op[1]}) = {result} ✓")

    print("\n🎉 All tests passed! The LRU Cache works beautifully!")


if __name__ == "__main__":
    test_lru_cache()
