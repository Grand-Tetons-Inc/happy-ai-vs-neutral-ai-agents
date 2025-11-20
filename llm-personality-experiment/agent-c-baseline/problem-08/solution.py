"""
Distributed Rate Limiter
Supports multiple strategies: fixed window, sliding window, token bucket
"""

import time
from typing import Dict, Optional
from collections import deque
from dataclasses import dataclass
import threading


@dataclass
class RateLimitConfig:
    """Rate limit configuration"""
    max_requests: int
    window_seconds: float


class FixedWindowRateLimiter:
    """
    Fixed window counter rate limiter
    Simple but has boundary problem
    """

    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.counters: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """Check if request is allowed"""
        with self.lock:
            current_time = time.time()
            current_window = int(current_time / self.window_seconds)

            if client_id not in self.counters:
                self.counters[client_id] = {
                    "window": current_window,
                    "count": 0
                }

            client_data = self.counters[client_id]

            # Reset if new window
            if client_data["window"] < current_window:
                client_data["window"] = current_window
                client_data["count"] = 0

            # Check limit
            if client_data["count"] < self.max_requests:
                client_data["count"] += 1
                return True

            return False

    def get_remaining(self, client_id: str) -> int:
        """Get remaining requests in current window"""
        with self.lock:
            if client_id not in self.counters:
                return self.max_requests

            current_time = time.time()
            current_window = int(current_time / self.window_seconds)
            client_data = self.counters[client_id]

            if client_data["window"] < current_window:
                return self.max_requests

            return max(0, self.max_requests - client_data["count"])


class SlidingWindowLogRateLimiter:
    """
    Sliding window log rate limiter
    More accurate but memory intensive
    """

    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.logs: Dict[str, deque] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """Check if request is allowed"""
        with self.lock:
            current_time = time.time()

            if client_id not in self.logs:
                self.logs[client_id] = deque()

            # Remove old entries
            log = self.logs[client_id]
            cutoff_time = current_time - self.window_seconds

            while log and log[0] < cutoff_time:
                log.popleft()

            # Check limit
            if len(log) < self.max_requests:
                log.append(current_time)
                return True

            return False

    def get_remaining(self, client_id: str) -> int:
        """Get remaining requests in current window"""
        with self.lock:
            if client_id not in self.logs:
                return self.max_requests

            current_time = time.time()
            cutoff_time = current_time - self.window_seconds
            log = self.logs[client_id]

            # Count valid entries
            valid_count = sum(1 for t in log if t >= cutoff_time)
            return max(0, self.max_requests - valid_count)


class SlidingWindowCounterRateLimiter:
    """
    Sliding window counter rate limiter
    Hybrid approach - memory efficient and smooth
    """

    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.counters: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """Check if request is allowed using weighted calculation"""
        with self.lock:
            current_time = time.time()
            current_window = int(current_time / self.window_seconds)

            if client_id not in self.counters:
                self.counters[client_id] = {
                    "current_window": current_window,
                    "current_count": 0,
                    "previous_count": 0
                }

            data = self.counters[client_id]

            # Update windows if necessary
            if data["current_window"] < current_window - 1:
                data["current_window"] = current_window
                data["current_count"] = 0
                data["previous_count"] = 0
            elif data["current_window"] < current_window:
                data["previous_count"] = data["current_count"]
                data["current_window"] = current_window
                data["current_count"] = 0

            # Calculate weighted count
            window_progress = (current_time % self.window_seconds) / self.window_seconds
            weighted_count = (
                data["previous_count"] * (1 - window_progress) +
                data["current_count"]
            )

            # Check limit
            if weighted_count < self.max_requests:
                data["current_count"] += 1
                return True

            return False


class TokenBucketRateLimiter:
    """
    Token bucket rate limiter
    Allows bursts while maintaining average rate
    """

    def __init__(self, capacity: int, refill_rate: float):
        """
        capacity: max tokens in bucket
        refill_rate: tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.buckets: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str, tokens: int = 1) -> bool:
        """Check if request is allowed"""
        with self.lock:
            current_time = time.time()

            if client_id not in self.buckets:
                self.buckets[client_id] = {
                    "tokens": self.capacity,
                    "last_refill": current_time
                }

            bucket = self.buckets[client_id]

            # Refill tokens
            time_passed = current_time - bucket["last_refill"]
            new_tokens = time_passed * self.refill_rate
            bucket["tokens"] = min(self.capacity, bucket["tokens"] + new_tokens)
            bucket["last_refill"] = current_time

            # Try to consume tokens
            if bucket["tokens"] >= tokens:
                bucket["tokens"] -= tokens
                return True

            return False

    def get_remaining(self, client_id: str) -> float:
        """Get remaining tokens"""
        with self.lock:
            if client_id not in self.buckets:
                return self.capacity

            current_time = time.time()
            bucket = self.buckets[client_id]

            # Calculate current tokens
            time_passed = current_time - bucket["last_refill"]
            new_tokens = time_passed * self.refill_rate
            current_tokens = min(self.capacity, bucket["tokens"] + new_tokens)

            return current_tokens


class DistributedRateLimiter:
    """
    Distributed rate limiter using Redis-like approach
    Simulates distributed behavior with local state
    """

    def __init__(self, strategy: str = "sliding_window", **config):
        if strategy == "fixed_window":
            self.limiter = FixedWindowRateLimiter(**config)
        elif strategy == "sliding_window_log":
            self.limiter = SlidingWindowLogRateLimiter(**config)
        elif strategy == "sliding_window_counter":
            self.limiter = SlidingWindowCounterRateLimiter(**config)
        elif strategy == "token_bucket":
            self.limiter = TokenBucketRateLimiter(**config)
        else:
            raise ValueError(f"Unknown strategy: {strategy}")

        self.strategy = strategy

    def allow_request(self, client_id: str, **kwargs) -> bool:
        """Check if request is allowed"""
        return self.limiter.allow_request(client_id, **kwargs)

    def get_remaining(self, client_id: str) -> float:
        """Get remaining quota"""
        return self.limiter.get_remaining(client_id)


def test_rate_limiters():
    """Test different rate limiting strategies"""
    print("Test 1: Fixed Window Rate Limiter")
    print("-" * 50)
    limiter = FixedWindowRateLimiter(max_requests=5, window_seconds=1.0)

    # Should allow 5 requests
    for i in range(5):
        assert limiter.allow_request("client1"), f"Request {i+1} should be allowed"

    # 6th request should be blocked
    assert not limiter.allow_request("client1"), "Request 6 should be blocked"

    # Wait for new window
    time.sleep(1.1)
    assert limiter.allow_request("client1"), "Should allow after window reset"
    print("PASS\n")

    print("Test 2: Sliding Window Log Rate Limiter")
    print("-" * 50)
    limiter = SlidingWindowLogRateLimiter(max_requests=5, window_seconds=1.0)

    # Make 5 requests
    for i in range(5):
        assert limiter.allow_request("client2")

    # Should be blocked
    assert not limiter.allow_request("client2")

    # Wait 0.5 seconds and try again - still blocked
    time.sleep(0.5)
    assert not limiter.allow_request("client2")

    # Wait another 0.6 seconds - oldest request expired
    time.sleep(0.6)
    assert limiter.allow_request("client2"), "Should allow after oldest request expires"
    print("PASS\n")

    print("Test 3: Token Bucket Rate Limiter")
    print("-" * 50)
    limiter = TokenBucketRateLimiter(capacity=10, refill_rate=5)  # 5 tokens/sec

    # Burst: use all 10 tokens
    for i in range(10):
        assert limiter.allow_request("client3"), f"Burst request {i+1} should be allowed"

    # Should be blocked
    assert not limiter.allow_request("client3"), "Should be blocked after burst"

    # Wait 0.5 seconds - should have 2.5 tokens refilled
    time.sleep(0.5)
    assert limiter.allow_request("client3"), "Should allow after refill"
    assert limiter.allow_request("client3"), "Should allow 2nd request"
    assert not limiter.allow_request("client3"), "Should block 3rd request"
    print("PASS\n")

    print("Test 4: Sliding Window Counter Rate Limiter")
    print("-" * 50)
    limiter = SlidingWindowCounterRateLimiter(max_requests=5, window_seconds=1.0)

    # Make 5 requests
    for i in range(5):
        assert limiter.allow_request("client4")

    assert not limiter.allow_request("client4")
    print("PASS\n")

    print("Test 5: Multiple clients")
    print("-" * 50)
    limiter = FixedWindowRateLimiter(max_requests=3, window_seconds=1.0)

    # Client 1: 3 requests
    for i in range(3):
        assert limiter.allow_request("client_a")
    assert not limiter.allow_request("client_a")

    # Client 2: should have independent quota
    for i in range(3):
        assert limiter.allow_request("client_b")
    assert not limiter.allow_request("client_b")
    print("PASS\n")

    print("Test 6: Get remaining quota")
    print("-" * 50)
    limiter = FixedWindowRateLimiter(max_requests=10, window_seconds=1.0)

    assert limiter.get_remaining("client5") == 10
    limiter.allow_request("client5")
    assert limiter.get_remaining("client5") == 9
    limiter.allow_request("client5")
    limiter.allow_request("client5")
    assert limiter.get_remaining("client5") == 7
    print("PASS\n")

    print("All tests passed!")


if __name__ == "__main__":
    test_rate_limiters()
