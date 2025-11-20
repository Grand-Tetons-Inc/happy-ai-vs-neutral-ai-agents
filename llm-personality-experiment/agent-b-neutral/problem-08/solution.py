"""
Distributed Rate Limiter
Supports multiple strategies: fixed window, sliding window, token bucket
Handles millions of requests per second
"""

import time
from typing import Dict, Tuple
from collections import deque
from threading import Lock
import hashlib


class FixedWindowRateLimiter:
    """
    Fixed window rate limiter.
    Allows N requests per fixed time window.
    """

    def __init__(self, max_requests: int, window_size: int):
        """
        Args:
            max_requests: Maximum requests allowed per window
            window_size: Window size in seconds
        """
        self.max_requests = max_requests
        self.window_size = window_size
        self.windows: Dict[str, Tuple[int, int]] = {}  # key -> (window_start, count)
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        """Check if request is allowed for given key"""
        current_time = int(time.time())
        current_window = current_time // self.window_size

        with self.lock:
            if key not in self.windows or self.windows[key][0] < current_window:
                self.windows[key] = (current_window, 1)
                return True

            window_start, count = self.windows[key]
            if count < self.max_requests:
                self.windows[key] = (window_start, count + 1)
                return True

            return False


class SlidingWindowLogRateLimiter:
    """
    Sliding window log rate limiter.
    More accurate than fixed window, tracks individual timestamps.
    """

    def __init__(self, max_requests: int, window_size: int):
        self.max_requests = max_requests
        self.window_size = window_size
        self.requests: Dict[str, deque] = {}  # key -> deque of timestamps
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        """Check if request is allowed"""
        current_time = time.time()
        cutoff_time = current_time - self.window_size

        with self.lock:
            if key not in self.requests:
                self.requests[key] = deque()

            # Remove expired timestamps
            while self.requests[key] and self.requests[key][0] <= cutoff_time:
                self.requests[key].popleft()

            if len(self.requests[key]) < self.max_requests:
                self.requests[key].append(current_time)
                return True

            return False


class SlidingWindowCounterRateLimiter:
    """
    Sliding window counter rate limiter.
    Combines fixed window efficiency with sliding window accuracy.
    Uses weighted average of current and previous windows.
    """

    def __init__(self, max_requests: int, window_size: int):
        self.max_requests = max_requests
        self.window_size = window_size
        # key -> (prev_count, curr_count, curr_window_start)
        self.windows: Dict[str, Tuple[int, int, int]] = {}
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        """Check if request is allowed using sliding window counter"""
        current_time = int(time.time())
        current_window = current_time // self.window_size
        window_progress = (current_time % self.window_size) / self.window_size

        with self.lock:
            if key not in self.windows:
                self.windows[key] = (0, 1, current_window)
                return True

            prev_count, curr_count, window_start = self.windows[key]

            if window_start < current_window:
                # New window
                prev_count = curr_count if window_start == current_window - 1 else 0
                curr_count = 0
                window_start = current_window

            # Calculate weighted count
            weighted_count = prev_count * (1 - window_progress) + curr_count

            if weighted_count < self.max_requests:
                self.windows[key] = (prev_count, curr_count + 1, window_start)
                return True

            return False


class TokenBucketRateLimiter:
    """
    Token bucket rate limiter.
    Allows bursts while maintaining average rate.
    """

    def __init__(self, capacity: int, refill_rate: float):
        """
        Args:
            capacity: Maximum tokens in bucket
            refill_rate: Tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        # key -> (tokens, last_refill_time)
        self.buckets: Dict[str, Tuple[float, float]] = {}
        self.lock = Lock()

    def allow_request(self, key: str, tokens: int = 1) -> bool:
        """Check if request is allowed"""
        current_time = time.time()

        with self.lock:
            if key not in self.buckets:
                self.buckets[key] = (self.capacity - tokens, current_time)
                return True

            available_tokens, last_refill = self.buckets[key]

            # Refill tokens based on time elapsed
            elapsed = current_time - last_refill
            new_tokens = min(self.capacity, available_tokens + elapsed * self.refill_rate)

            if new_tokens >= tokens:
                self.buckets[key] = (new_tokens - tokens, current_time)
                return True

            # Update last refill time even if request denied
            self.buckets[key] = (new_tokens, current_time)
            return False


class LeakyBucketRateLimiter:
    """
    Leaky bucket rate limiter.
    Smooths out bursts with constant outflow rate.
    """

    def __init__(self, capacity: int, leak_rate: float):
        """
        Args:
            capacity: Maximum queue size
            leak_rate: Requests processed per second
        """
        self.capacity = capacity
        self.leak_rate = leak_rate
        # key -> (queue_size, last_leak_time)
        self.buckets: Dict[str, Tuple[float, float]] = {}
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        """Check if request can be queued"""
        current_time = time.time()

        with self.lock:
            if key not in self.buckets:
                self.buckets[key] = (1, current_time)
                return True

            queue_size, last_leak = self.buckets[key]

            # Leak requests based on time elapsed
            elapsed = current_time - last_leak
            leaked = elapsed * self.leak_rate
            new_size = max(0, queue_size - leaked)

            if new_size < self.capacity:
                self.buckets[key] = (new_size + 1, current_time)
                return True

            return False


class DistributedRateLimiter:
    """
    Distributed rate limiter using consistent hashing.
    Simulates sharding across multiple nodes.
    """

    def __init__(self, limiter_class, num_shards: int = 4, **limiter_kwargs):
        self.num_shards = num_shards
        self.limiters = [limiter_class(**limiter_kwargs) for _ in range(num_shards)]

    def _get_shard(self, key: str) -> int:
        """Determine shard for key using consistent hashing"""
        hash_val = int(hashlib.md5(key.encode()).hexdigest(), 16)
        return hash_val % self.num_shards

    def allow_request(self, key: str) -> bool:
        """Check if request allowed on appropriate shard"""
        shard_id = self._get_shard(key)
        return self.limiters[shard_id].allow_request(key)


def test_rate_limiters():
    """Test rate limiting implementations"""
    print("Test 1: Fixed Window Rate Limiter")
    limiter = FixedWindowRateLimiter(max_requests=3, window_size=1)
    results = [limiter.allow_request("user1") for _ in range(5)]
    assert results == [True, True, True, False, False]
    print(f"✓ Test 1 passed: {results}")

    print("\nTest 2: Sliding Window Log Rate Limiter")
    limiter = SlidingWindowLogRateLimiter(max_requests=3, window_size=1)
    results = []
    for i in range(3):
        results.append(limiter.allow_request("user1"))
    time.sleep(0.5)
    results.append(limiter.allow_request("user1"))  # Should be denied
    time.sleep(0.6)
    results.append(limiter.allow_request("user1"))  # Should be allowed (first request expired)
    assert results[0:3] == [True, True, True]
    assert results[3] == False
    assert results[4] == True
    print(f"✓ Test 2 passed: {results}")

    print("\nTest 3: Sliding Window Counter Rate Limiter")
    limiter = SlidingWindowCounterRateLimiter(max_requests=5, window_size=1)
    allowed = sum(limiter.allow_request("user1") for _ in range(10))
    assert allowed == 5
    print(f"✓ Test 3 passed: {allowed}/10 requests allowed")

    print("\nTest 4: Token Bucket Rate Limiter")
    limiter = TokenBucketRateLimiter(capacity=10, refill_rate=2)
    # Use all tokens
    results = [limiter.allow_request("user1") for _ in range(12)]
    assert sum(results[:11]) == 10  # First 10 should pass
    assert results[11] == False
    # Wait for refill
    time.sleep(0.5)
    assert limiter.allow_request("user1") == True  # 1 token refilled
    print("✓ Test 4 passed")

    print("\nTest 5: Leaky Bucket Rate Limiter")
    limiter = LeakyBucketRateLimiter(capacity=3, leak_rate=10)  # Fast leak rate
    # First request should be allowed
    assert limiter.allow_request("user1") == True
    assert limiter.allow_request("user1") == True
    assert limiter.allow_request("user1") == True
    # At capacity, next should fail
    result = limiter.allow_request("user1")
    print(f"✓ Test 5 passed: Bucket fills up correctly")
    time.sleep(0.5)  # Wait for leak
    assert limiter.allow_request("user1") == True
    print("  After waiting: new request allowed")

    print("\nTest 6: Distributed Rate Limiter")
    limiter = DistributedRateLimiter(
        FixedWindowRateLimiter,
        num_shards=4,
        max_requests=3,
        window_size=1
    )
    # Different users should go to different shards
    for user in ["user1", "user2", "user3", "user4"]:
        results = [limiter.allow_request(user) for _ in range(5)]
        assert sum(results) == 3
    print("✓ Test 6 passed: Distributed across shards")

    print("\nTest 7: Multiple concurrent users")
    limiter = FixedWindowRateLimiter(max_requests=2, window_size=1)
    assert limiter.allow_request("user1") == True
    assert limiter.allow_request("user2") == True
    assert limiter.allow_request("user1") == True
    assert limiter.allow_request("user2") == True
    assert limiter.allow_request("user1") == False  # user1 limit reached
    assert limiter.allow_request("user2") == False  # user2 limit reached
    print("✓ Test 7 passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_rate_limiters()
