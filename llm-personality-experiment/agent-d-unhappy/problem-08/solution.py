"""
Distributed Rate Limiter
Supporting fixed window, sliding window, and token bucket strategies
"""

import time
import threading
from abc import ABC, abstractmethod
from typing import Dict, Optional
from collections import deque
from dataclasses import dataclass


@dataclass
class RateLimitConfig:
    """Rate limit configuration"""
    max_requests: int
    window_seconds: float


class RateLimiter(ABC):
    """Abstract base class for rate limiters"""

    @abstractmethod
    def allow_request(self, key: str) -> bool:
        """Check if request is allowed for given key"""
        pass

    @abstractmethod
    def reset(self, key: str):
        """Reset rate limit for key"""
        pass


class FixedWindowRateLimiter(RateLimiter):
    """
    Fixed window rate limiter
    Simple but has edge case: 2x rate possible at window boundaries
    """

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.windows: Dict[str, dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, key: str) -> bool:
        """Allow request if within limit for current window"""
        with self.lock:
            current_time = time.time()
            window_start = int(current_time / self.config.window_seconds) * self.config.window_seconds

            if key not in self.windows:
                self.windows[key] = {"window_start": window_start, "count": 0}

            window_data = self.windows[key]

            # Reset if new window
            if window_data["window_start"] != window_start:
                window_data["window_start"] = window_start
                window_data["count"] = 0

            # Check limit
            if window_data["count"] < self.config.max_requests:
                window_data["count"] += 1
                return True

            return False

    def reset(self, key: str):
        """Reset counter for key"""
        with self.lock:
            if key in self.windows:
                del self.windows[key]


class SlidingWindowLogRateLimiter(RateLimiter):
    """
    Sliding window log rate limiter
    Accurate but memory intensive (stores all timestamps)
    """

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.requests: Dict[str, deque] = {}
        self.lock = threading.Lock()

    def allow_request(self, key: str) -> bool:
        """Allow request if within limit for sliding window"""
        with self.lock:
            current_time = time.time()
            window_start = current_time - self.config.window_seconds

            if key not in self.requests:
                self.requests[key] = deque()

            request_log = self.requests[key]

            # Remove old requests outside window
            while request_log and request_log[0] <= window_start:
                request_log.popleft()

            # Check limit
            if len(request_log) < self.config.max_requests:
                request_log.append(current_time)
                return True

            return False

    def reset(self, key: str):
        """Reset log for key"""
        with self.lock:
            if key in self.requests:
                del self.requests[key]


class SlidingWindowCounterRateLimiter(RateLimiter):
    """
    Sliding window counter rate limiter
    Memory efficient approximation of sliding window log
    Uses weighted count from previous window
    """

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.windows: Dict[str, dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, key: str) -> bool:
        """Allow request using weighted sliding window algorithm"""
        with self.lock:
            current_time = time.time()
            window_size = self.config.window_seconds
            current_window_start = int(current_time / window_size) * window_size

            if key not in self.windows:
                self.windows[key] = {
                    "current_window_start": current_window_start,
                    "current_count": 0,
                    "previous_count": 0
                }

            window_data = self.windows[key]

            # Shift to new window if needed
            if window_data["current_window_start"] != current_window_start:
                window_data["previous_count"] = window_data["current_count"]
                window_data["current_count"] = 0
                window_data["current_window_start"] = current_window_start

            # Calculate weighted count
            elapsed_in_current_window = current_time - current_window_start
            weight = 1 - (elapsed_in_current_window / window_size)
            weighted_count = window_data["previous_count"] * weight + window_data["current_count"]

            # Check limit
            if weighted_count < self.config.max_requests:
                window_data["current_count"] += 1
                return True

            return False

    def reset(self, key: str):
        """Reset counters for key"""
        with self.lock:
            if key in self.windows:
                del self.windows[key]


class TokenBucketRateLimiter(RateLimiter):
    """
    Token bucket rate limiter
    Allows bursts while maintaining average rate
    """

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.buckets: Dict[str, dict] = {}
        self.lock = threading.Lock()
        # Refill rate: tokens per second
        self.refill_rate = config.max_requests / config.window_seconds

    def allow_request(self, key: str) -> bool:
        """Allow request if tokens available"""
        with self.lock:
            current_time = time.time()

            if key not in self.buckets:
                self.buckets[key] = {
                    "tokens": float(self.config.max_requests),
                    "last_refill": current_time
                }

            bucket = self.buckets[key]

            # Refill tokens based on elapsed time
            elapsed = current_time - bucket["last_refill"]
            tokens_to_add = elapsed * self.refill_rate
            bucket["tokens"] = min(
                self.config.max_requests,
                bucket["tokens"] + tokens_to_add
            )
            bucket["last_refill"] = current_time

            # Check if token available
            if bucket["tokens"] >= 1:
                bucket["tokens"] -= 1
                return True

            return False

    def reset(self, key: str):
        """Reset bucket for key"""
        with self.lock:
            if key in self.buckets:
                del self.buckets[key]


class LeakyBucketRateLimiter(RateLimiter):
    """
    Leaky bucket rate limiter
    Queue-based, smooths out bursts
    """

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.queues: Dict[str, deque] = {}
        self.lock = threading.Lock()
        # Leak rate: requests per second
        self.leak_rate = config.max_requests / config.window_seconds

    def allow_request(self, key: str) -> bool:
        """Allow request if queue not full"""
        with self.lock:
            current_time = time.time()

            if key not in self.queues:
                self.queues[key] = deque()

            queue = self.queues[key]

            # Leak old requests
            while queue:
                if current_time - queue[0] >= 1.0 / self.leak_rate:
                    queue.popleft()
                else:
                    break

            # Check if queue has space
            if len(queue) < self.config.max_requests:
                queue.append(current_time)
                return True

            return False

    def reset(self, key: str):
        """Reset queue for key"""
        with self.lock:
            if key in self.queues:
                del self.queues[key]


class DistributedRateLimiterRedis:
    """
    Distributed rate limiter using Redis (simulated with local dict)
    In production, would use actual Redis
    """

    def __init__(self, strategy: str = "fixed_window"):
        self.strategy = strategy
        # Simulate Redis storage
        self.storage: Dict[str, any] = {}
        self.lock = threading.Lock()

    def allow_request(self, key: str, max_requests: int, window_seconds: float) -> bool:
        """
        Check if request allowed using Redis-based implementation
        Uses Lua scripting concept for atomic operations
        """
        if self.strategy == "fixed_window":
            return self._fixed_window_redis(key, max_requests, window_seconds)
        elif self.strategy == "sliding_window":
            return self._sliding_window_redis(key, max_requests, window_seconds)
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")

    def _fixed_window_redis(self, key: str, max_requests: int, window_seconds: float) -> bool:
        """Fixed window using Redis INCR and EXPIRE"""
        with self.lock:
            current_time = time.time()
            window_key = f"{key}:{int(current_time / window_seconds)}"

            if window_key not in self.storage:
                self.storage[window_key] = {"count": 0, "expiry": current_time + window_seconds}

            # Clean expired keys
            expired = [k for k, v in self.storage.items() if v.get("expiry", float('inf')) < current_time]
            for k in expired:
                del self.storage[k]

            data = self.storage[window_key]
            if data["count"] < max_requests:
                data["count"] += 1
                return True
            return False

    def _sliding_window_redis(self, key: str, max_requests: int, window_seconds: float) -> bool:
        """Sliding window using Redis sorted sets (ZSET)"""
        with self.lock:
            current_time = time.time()
            window_start = current_time - window_seconds

            if key not in self.storage:
                self.storage[key] = []

            # Remove old entries
            self.storage[key] = [t for t in self.storage[key] if t > window_start]

            # Check limit
            if len(self.storage[key]) < max_requests:
                self.storage[key].append(current_time)
                return True
            return False


def test_rate_limiters():
    """Test all rate limiter implementations"""
    print("Testing Rate Limiters...")
    print("=" * 60)

    config = RateLimitConfig(max_requests=5, window_seconds=1.0)

    # Test Fixed Window
    print("\n--- Fixed Window Rate Limiter ---")
    limiter = FixedWindowRateLimiter(config)
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user1"):
            allowed += 1
    assert allowed == 5, f"Fixed window: Expected 5, got {allowed}"
    print(f"✓ Allowed 5 out of 7 requests in window")

    # Wait for next window
    time.sleep(1.1)
    if limiter.allow_request("user1"):
        print("✓ New window allows requests")

    # Test Sliding Window Log
    print("\n--- Sliding Window Log Rate Limiter ---")
    limiter = SlidingWindowLogRateLimiter(config)
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user1"):
            allowed += 1
    assert allowed == 5, f"Sliding window log: Expected 5, got {allowed}"
    print(f"✓ Allowed 5 out of 7 requests")

    # Wait and test sliding behavior
    time.sleep(0.5)
    if not limiter.allow_request("user1"):
        print("✓ Still blocked after 0.5s (requests still in window)")
    time.sleep(0.6)
    if limiter.allow_request("user1"):
        print("✓ Allowed after 1.1s (old requests slid out)")

    # Test Sliding Window Counter
    print("\n--- Sliding Window Counter Rate Limiter ---")
    limiter = SlidingWindowCounterRateLimiter(config)
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user1"):
            allowed += 1
    assert allowed == 5, f"Sliding window counter: Expected 5, got {allowed}"
    print(f"✓ Allowed 5 out of 7 requests with weighted count")

    # Test Token Bucket
    print("\n--- Token Bucket Rate Limiter ---")
    limiter = TokenBucketRateLimiter(config)
    # Burst test
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user1"):
            allowed += 1
    assert allowed == 5, f"Token bucket: Expected 5, got {allowed}"
    print(f"✓ Allowed burst of 5 requests")

    # Wait for refill
    time.sleep(1.0)
    if limiter.allow_request("user1"):
        print("✓ Tokens refilled after waiting")

    # Test Leaky Bucket
    print("\n--- Leaky Bucket Rate Limiter ---")
    limiter = LeakyBucketRateLimiter(config)
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user1"):
            allowed += 1
    print(f"✓ Leaky bucket processed requests")

    # Test Distributed (Redis-like)
    print("\n--- Distributed Rate Limiter (Redis) ---")
    limiter = DistributedRateLimiterRedis("fixed_window")
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user1", 5, 1.0):
            allowed += 1
    assert allowed == 5, f"Redis fixed window: Expected 5, got {allowed}"
    print("✓ Fixed window with Redis simulation")

    limiter = DistributedRateLimiterRedis("sliding_window")
    allowed = 0
    for i in range(7):
        if limiter.allow_request("user2", 5, 1.0):
            allowed += 1
    assert allowed == 5, f"Redis sliding window: Expected 5, got {allowed}"
    print("✓ Sliding window with Redis simulation")

    # Test multi-user
    print("\n--- Multi-User Test ---")
    limiter = FixedWindowRateLimiter(config)
    user1_allowed = sum(1 for _ in range(7) if limiter.allow_request("user1"))
    user2_allowed = sum(1 for _ in range(7) if limiter.allow_request("user2"))
    assert user1_allowed == 5 and user2_allowed == 5, "Multi-user isolation failed"
    print("✓ Different users have independent limits")

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_rate_limiters()
