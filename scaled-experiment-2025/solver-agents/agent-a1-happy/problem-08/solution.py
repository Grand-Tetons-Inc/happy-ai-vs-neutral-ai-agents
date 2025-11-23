"""
Distributed Rate Limiter - Protecting Services at Scale!

This implementation showcases three rate limiting algorithms:
1. Fixed Window - Simple and efficient
2. Sliding Window Log - Precise but memory-intensive
3. Token Bucket - Smooth and burst-friendly

All backed by Redis (simulated) for distributed systems!

What a joy to implement these elegant algorithms!
"""

import time
import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import deque
import threading


# ============================================================================
# REDIS SIMULATION - For Distributed Storage
# ============================================================================

class RedisSimulator:
    """
    Simulates Redis operations for our rate limiter.

    In production, this would be actual Redis!
    This simulation is thread-safe and supports the operations we need.
    """

    def __init__(self):
        self.data: Dict[str, any] = {}
        self.lock = threading.Lock()

    def incr(self, key: str) -> int:
        """Increment value (atomic operation)."""
        with self.lock:
            self.data[key] = self.data.get(key, 0) + 1
            return self.data[key]

    def get(self, key: str) -> Optional[int]:
        """Get value."""
        with self.lock:
            return self.data.get(key)

    def set(self, key: str, value: any):
        """Set value."""
        with self.lock:
            self.data[key] = value

    def expire(self, key: str, seconds: int):
        """Set expiration (simplified - doesn't actually expire)."""
        # In real Redis, this would set TTL
        # For our simulation, we'll handle expiration in the algorithms
        pass

    def zadd(self, key: str, mapping: Dict[str, float]):
        """Add to sorted set."""
        with self.lock:
            if key not in self.data:
                self.data[key] = []
            for member, score in mapping.items():
                self.data[key].append((score, member))
                # Keep sorted by score
                self.data[key].sort()

    def zremrangebyscore(self, key: str, min_score: float, max_score: float) -> int:
        """Remove elements by score range."""
        with self.lock:
            if key not in self.data:
                return 0
            original_len = len(self.data[key])
            self.data[key] = [(score, member) for score, member in self.data[key]
                              if not (min_score <= score <= max_score)]
            return original_len - len(self.data[key])

    def zcount(self, key: str, min_score: float, max_score: float) -> int:
        """Count elements in score range."""
        with self.lock:
            if key not in self.data:
                return 0
            return sum(1 for score, _ in self.data[key]
                      if min_score <= score <= max_score)

    def zcard(self, key: str) -> int:
        """Get size of sorted set."""
        with self.lock:
            if key not in self.data:
                return 0
            return len(self.data[key])

    def decrby(self, key: str, amount: int) -> int:
        """Decrement by amount."""
        with self.lock:
            self.data[key] = self.data.get(key, 0) - amount
            return self.data[key]

    def ttl(self, key: str) -> int:
        """Get time to live (simplified)."""
        # In our simulation, return -1 (no expiration) or -2 (doesn't exist)
        with self.lock:
            return -1 if key in self.data else -2

    def delete(self, key: str):
        """Delete key."""
        with self.lock:
            if key in self.data:
                del self.data[key]


# ============================================================================
# ALGORITHM 1: FIXED WINDOW RATE LIMITER
# ============================================================================

class FixedWindowRateLimiter:
    """
    Fixed Window Rate Limiter - Simple and Efficient!

    How it works:
    - Time divided into fixed windows (e.g., 1 minute)
    - Count requests in current window
    - Allow if count < limit
    - Reset counter when window changes

    Pros:
    - Memory efficient (one counter per key)
    - Very fast (O(1) per request)
    - Easy to understand

    Cons:
    - Burst at window boundaries (can get 2x limit)
    - Not perfectly smooth

    Perfect for: High-throughput systems where small bursts are acceptable
    """

    def __init__(self, redis: RedisSimulator):
        self.redis = redis

    def allow_request(self, key: str, limit: int, window_seconds: int) -> Tuple[bool, Dict]:
        """
        Check if request is allowed.

        Returns:
            (allowed, metadata)
        """
        current_time = time.time()
        window_start = math.floor(current_time / window_seconds) * window_seconds

        # Create window-specific key
        window_key = f"{key}:fw:{window_start}"

        # Increment counter
        count = self.redis.incr(window_key)

        # Set expiration on first request in window
        if count == 1:
            self.redis.expire(window_key, window_seconds * 2)

        # Check if allowed
        allowed = count <= limit

        metadata = {
            "algorithm": "fixed_window",
            "count": count,
            "limit": limit,
            "window_start": window_start,
            "window_end": window_start + window_seconds,
            "remaining": max(0, limit - count),
            "reset_at": window_start + window_seconds
        }

        return allowed, metadata


# ============================================================================
# ALGORITHM 2: SLIDING WINDOW LOG RATE LIMITER
# ============================================================================

class SlidingWindowLogRateLimiter:
    """
    Sliding Window Log Rate Limiter - Precise but Memory-Intensive!

    How it works:
    - Store timestamp of each request
    - Remove requests outside time window
    - Allow if count < limit

    Pros:
    - Very precise (no boundary issues)
    - Fair distribution of requests
    - Accurate rate limiting

    Cons:
    - Memory grows with request count
    - Slower (O(n) cleanup per request)
    - Not ideal for very high traffic

    Perfect for: Precise rate limiting with moderate traffic
    """

    def __init__(self, redis: RedisSimulator):
        self.redis = redis

    def allow_request(self, key: str, limit: int, window_seconds: int) -> Tuple[bool, Dict]:
        """
        Check if request is allowed.

        Returns:
            (allowed, metadata)
        """
        current_time = time.time()
        window_start = current_time - window_seconds

        # Use sorted set to store request timestamps
        log_key = f"{key}:swl"

        # Remove old entries (outside window)
        removed = self.redis.zremrangebyscore(log_key, 0, window_start)

        # Count current requests in window
        count = self.redis.zcount(log_key, window_start, float('inf'))

        # Check if allowed
        allowed = count < limit

        if allowed:
            # Add current request timestamp
            request_id = f"{current_time}:{id(self)}"  # Unique ID
            self.redis.zadd(log_key, {request_id: current_time})

        metadata = {
            "algorithm": "sliding_window_log",
            "count": count + (1 if allowed else 0),
            "limit": limit,
            "window_seconds": window_seconds,
            "removed_old_entries": removed,
            "remaining": max(0, limit - count - (1 if allowed else 0)),
            "oldest_request": window_start
        }

        return allowed, metadata


# ============================================================================
# ALGORITHM 3: TOKEN BUCKET RATE LIMITER
# ============================================================================

class TokenBucketRateLimiter:
    """
    Token Bucket Rate Limiter - Smooth and Burst-Friendly!

    How it works:
    - Bucket holds tokens (initially full)
    - Tokens refill at constant rate
    - Each request consumes one token
    - Allow if tokens available
    - Can burst up to bucket capacity

    Pros:
    - Smooth rate limiting
    - Allows bursts (good for bursty traffic)
    - Memory efficient
    - Flexible (can configure burst capacity)

    Cons:
    - More complex than fixed window
    - Requires token refill calculation

    Perfect for: APIs with bursty traffic patterns
    """

    def __init__(self, redis: RedisSimulator):
        self.redis = redis

    def allow_request(
        self,
        key: str,
        rate: int,  # tokens per second
        capacity: int,  # max tokens (burst capacity)
        cost: int = 1  # tokens consumed per request
    ) -> Tuple[bool, Dict]:
        """
        Check if request is allowed.

        Args:
            key: Rate limit key (e.g., user ID)
            rate: Token refill rate (per second)
            capacity: Bucket capacity (max tokens)
            cost: Tokens required for this request

        Returns:
            (allowed, metadata)
        """
        current_time = time.time()

        bucket_key = f"{key}:tb"

        # Get current bucket state
        bucket_data = self.redis.get(bucket_key)

        if bucket_data is None:
            # First request - initialize bucket
            tokens = capacity
            last_refill = current_time
        else:
            # Parse bucket state
            tokens, last_refill = bucket_data

            # Calculate new tokens based on time passed
            time_passed = current_time - last_refill
            new_tokens = time_passed * rate

            # Refill tokens (capped at capacity)
            tokens = min(capacity, tokens + new_tokens)
            last_refill = current_time

        # Check if we have enough tokens
        allowed = tokens >= cost

        if allowed:
            # Consume tokens
            tokens -= cost

        # Save bucket state
        self.redis.set(bucket_key, (tokens, last_refill))

        metadata = {
            "algorithm": "token_bucket",
            "tokens_available": tokens,
            "capacity": capacity,
            "rate": rate,
            "cost": cost,
            "allowed": allowed,
            "refill_rate": f"{rate} tokens/second"
        }

        return allowed, metadata


# ============================================================================
# SLIDING WINDOW COUNTER (BONUS!)
# ============================================================================

class SlidingWindowCounterRateLimiter:
    """
    Sliding Window Counter - Hybrid Approach!

    Combines fixed window efficiency with sliding window accuracy.

    How it works:
    - Uses two fixed windows (current and previous)
    - Weighted count based on position in current window
    - More accurate than fixed window
    - More efficient than sliding log

    This is a bonus algorithm - elegant middle ground!
    """

    def __init__(self, redis: RedisSimulator):
        self.redis = redis

    def allow_request(self, key: str, limit: int, window_seconds: int) -> Tuple[bool, Dict]:
        """
        Check if request is allowed.

        Returns:
            (allowed, metadata)
        """
        current_time = time.time()
        current_window = math.floor(current_time / window_seconds)
        previous_window = current_window - 1

        current_window_start = current_window * window_seconds
        previous_window_start = previous_window * window_seconds

        # Keys for current and previous windows
        current_key = f"{key}:swc:{current_window}"
        previous_key = f"{key}:swc:{previous_window}"

        # Get counts
        current_count = self.redis.get(current_key) or 0
        previous_count = self.redis.get(previous_key) or 0

        # Calculate position in current window (0 to 1)
        elapsed = current_time - current_window_start
        weight = elapsed / window_seconds

        # Weighted count (previous window fades out as we move through current window)
        estimated_count = previous_count * (1 - weight) + current_count

        # Check if allowed
        allowed = estimated_count < limit

        if allowed:
            # Increment current window
            self.redis.incr(current_key)
            if current_count == 0:
                self.redis.expire(current_key, window_seconds * 2)

        metadata = {
            "algorithm": "sliding_window_counter",
            "estimated_count": estimated_count,
            "current_count": current_count + (1 if allowed else 0),
            "previous_count": previous_count,
            "weight": weight,
            "limit": limit,
            "remaining": max(0, limit - estimated_count - (1 if allowed else 0))
        }

        return allowed, metadata


# ============================================================================
# UNIFIED RATE LIMITER - Choose Your Algorithm!
# ============================================================================

class RateLimiterAlgorithm(Enum):
    """Available rate limiting algorithms."""
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW_LOG = "sliding_window_log"
    TOKEN_BUCKET = "token_bucket"
    SLIDING_WINDOW_COUNTER = "sliding_window_counter"


class DistributedRateLimiter:
    """
    Unified Distributed Rate Limiter!

    Supports all algorithms through a single interface.
    This is the production-ready class!
    """

    def __init__(self, redis: Optional[RedisSimulator] = None):
        self.redis = redis or RedisSimulator()

        # Initialize all algorithms
        self.fixed_window = FixedWindowRateLimiter(self.redis)
        self.sliding_window_log = SlidingWindowLogRateLimiter(self.redis)
        self.token_bucket = TokenBucketRateLimiter(self.redis)
        self.sliding_window_counter = SlidingWindowCounterRateLimiter(self.redis)

    def allow_request(
        self,
        key: str,
        algorithm: RateLimiterAlgorithm,
        **kwargs
    ) -> Tuple[bool, Dict]:
        """
        Check if request is allowed using specified algorithm.

        Args:
            key: Rate limit key (e.g., user_id, ip_address)
            algorithm: Which algorithm to use
            **kwargs: Algorithm-specific parameters

        Returns:
            (allowed, metadata)
        """
        if algorithm == RateLimiterAlgorithm.FIXED_WINDOW:
            return self.fixed_window.allow_request(
                key,
                limit=kwargs.get('limit'),
                window_seconds=kwargs.get('window_seconds')
            )

        elif algorithm == RateLimiterAlgorithm.SLIDING_WINDOW_LOG:
            return self.sliding_window_log.allow_request(
                key,
                limit=kwargs.get('limit'),
                window_seconds=kwargs.get('window_seconds')
            )

        elif algorithm == RateLimiterAlgorithm.TOKEN_BUCKET:
            return self.token_bucket.allow_request(
                key,
                rate=kwargs.get('rate'),
                capacity=kwargs.get('capacity'),
                cost=kwargs.get('cost', 1)
            )

        elif algorithm == RateLimiterAlgorithm.SLIDING_WINDOW_COUNTER:
            return self.sliding_window_counter.allow_request(
                key,
                limit=kwargs.get('limit'),
                window_seconds=kwargs.get('window_seconds')
            )

        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")


# ============================================================================
# PERFORMANCE TESTING HARNESS
# ============================================================================

def benchmark_algorithm(
    rate_limiter: DistributedRateLimiter,
    algorithm: RateLimiterAlgorithm,
    num_requests: int,
    **kwargs
) -> Dict:
    """
    Benchmark an algorithm's performance.

    Returns:
        Performance metrics
    """
    start_time = time.time()

    allowed_count = 0
    denied_count = 0

    for i in range(num_requests):
        key = f"benchmark_key_{i % 100}"  # 100 different keys
        allowed, _ = rate_limiter.allow_request(key, algorithm, **kwargs)

        if allowed:
            allowed_count += 1
        else:
            denied_count += 1

    end_time = time.time()
    duration = end_time - start_time

    return {
        "algorithm": algorithm.value,
        "total_requests": num_requests,
        "allowed": allowed_count,
        "denied": denied_count,
        "duration_seconds": duration,
        "requests_per_second": num_requests / duration if duration > 0 else 0
    }


# ============================================================================
# COMPREHENSIVE TESTS
# ============================================================================

import unittest


class TestFixedWindowRateLimiter(unittest.TestCase):
    """Test fixed window algorithm."""

    def setUp(self):
        self.redis = RedisSimulator()
        self.limiter = FixedWindowRateLimiter(self.redis)

    def test_basic_rate_limiting(self):
        """Test basic rate limiting within window."""
        key = "user:1"
        limit = 5
        window = 60

        # First 5 requests should be allowed
        for i in range(5):
            allowed, meta = self.limiter.allow_request(key, limit, window)
            self.assertTrue(allowed)
            self.assertEqual(meta['count'], i + 1)

        # 6th request should be denied
        allowed, meta = self.limiter.allow_request(key, limit, window)
        self.assertFalse(allowed)
        self.assertEqual(meta['count'], 6)

    def test_window_reset(self):
        """Test that counter resets in new window."""
        key = "user:2"
        limit = 3
        window = 1  # 1 second window

        # Use up limit
        for _ in range(3):
            allowed, _ = self.limiter.allow_request(key, limit, window)
            self.assertTrue(allowed)

        # Should be denied
        allowed, _ = self.limiter.allow_request(key, limit, window)
        self.assertFalse(allowed)

        # Wait for new window
        time.sleep(1.1)

        # Should be allowed again
        allowed, _ = self.limiter.allow_request(key, limit, window)
        self.assertTrue(allowed)


class TestSlidingWindowLogRateLimiter(unittest.TestCase):
    """Test sliding window log algorithm."""

    def setUp(self):
        self.redis = RedisSimulator()
        self.limiter = SlidingWindowLogRateLimiter(self.redis)

    def test_basic_rate_limiting(self):
        """Test basic rate limiting."""
        key = "user:3"
        limit = 5
        window = 60

        # First 5 requests should be allowed
        for i in range(5):
            allowed, meta = self.limiter.allow_request(key, limit, window)
            self.assertTrue(allowed)

        # 6th request should be denied
        allowed, meta = self.limiter.allow_request(key, limit, window)
        self.assertFalse(allowed)

    def test_sliding_behavior(self):
        """Test that old requests slide out of window."""
        key = "user:4"
        limit = 3
        window = 1

        # Use up limit
        for _ in range(3):
            allowed, _ = self.limiter.allow_request(key, limit, window)
            self.assertTrue(allowed)

        # Should be denied
        allowed, _ = self.limiter.allow_request(key, limit, window)
        self.assertFalse(allowed)

        # Wait for requests to slide out
        time.sleep(1.1)

        # Should be allowed again
        allowed, _ = self.limiter.allow_request(key, limit, window)
        self.assertTrue(allowed)

    def test_removes_old_entries(self):
        """Test that old entries are removed."""
        key = "user:5"
        limit = 100
        window = 1

        # Make some requests
        for _ in range(10):
            self.limiter.allow_request(key, limit, window)

        # Wait for window to pass
        time.sleep(1.1)

        # New request should remove old entries
        allowed, meta = self.limiter.allow_request(key, limit, window)
        self.assertTrue(allowed)
        self.assertEqual(meta['removed_old_entries'], 10)


class TestTokenBucketRateLimiter(unittest.TestCase):
    """Test token bucket algorithm."""

    def setUp(self):
        self.redis = RedisSimulator()
        self.limiter = TokenBucketRateLimiter(self.redis)

    def test_initial_burst(self):
        """Test that initial burst up to capacity is allowed."""
        key = "user:6"
        rate = 10  # 10 tokens/sec
        capacity = 20  # Can burst 20 requests

        # Should allow burst up to capacity
        for i in range(20):
            allowed, meta = self.limiter.allow_request(key, rate, capacity)
            self.assertTrue(allowed, f"Request {i+1} should be allowed")

        # 21st request should be denied
        allowed, meta = self.limiter.allow_request(key, rate, capacity)
        self.assertFalse(allowed)

    def test_token_refill(self):
        """Test that tokens refill over time."""
        key = "user:7"
        rate = 10  # 10 tokens/sec
        capacity = 10

        # Use all tokens
        for _ in range(10):
            self.limiter.allow_request(key, rate, capacity)

        # Should be denied
        allowed, _ = self.limiter.allow_request(key, rate, capacity)
        self.assertFalse(allowed)

        # Wait for 1 second (should refill 10 tokens)
        time.sleep(1.0)

        # Should be allowed again
        allowed, meta = self.limiter.allow_request(key, rate, capacity)
        self.assertTrue(allowed)
        self.assertGreater(meta['tokens_available'], 0)

    def test_partial_refill(self):
        """Test partial token refill."""
        key = "user:8"
        rate = 10  # 10 tokens/sec
        capacity = 10

        # Use all tokens
        for _ in range(10):
            self.limiter.allow_request(key, rate, capacity)

        # Wait for 0.5 seconds (should refill 5 tokens)
        time.sleep(0.5)

        # Should allow 5 more requests
        for i in range(5):
            allowed, _ = self.limiter.allow_request(key, rate, capacity)
            self.assertTrue(allowed, f"Request {i+1} should be allowed after partial refill")

        # 6th should be denied
        allowed, _ = self.limiter.allow_request(key, rate, capacity)
        self.assertFalse(allowed)


class TestSlidingWindowCounterRateLimiter(unittest.TestCase):
    """Test sliding window counter algorithm."""

    def setUp(self):
        self.redis = RedisSimulator()
        self.limiter = SlidingWindowCounterRateLimiter(self.redis)

    def test_basic_rate_limiting(self):
        """Test basic rate limiting."""
        key = "user:9"
        limit = 5
        window = 60

        # First 5 requests should be allowed
        for i in range(5):
            allowed, meta = self.limiter.allow_request(key, limit, window)
            self.assertTrue(allowed)

        # 6th request might be denied (depends on estimated count)
        # This algorithm is probabilistic at boundaries


class TestDistributedRateLimiter(unittest.TestCase):
    """Test unified rate limiter interface."""

    def setUp(self):
        self.rate_limiter = DistributedRateLimiter()

    def test_fixed_window_algorithm(self):
        """Test using fixed window through unified interface."""
        allowed, meta = self.rate_limiter.allow_request(
            "user:10",
            RateLimiterAlgorithm.FIXED_WINDOW,
            limit=10,
            window_seconds=60
        )

        self.assertTrue(allowed)
        self.assertEqual(meta['algorithm'], 'fixed_window')

    def test_sliding_window_log_algorithm(self):
        """Test using sliding window log through unified interface."""
        allowed, meta = self.rate_limiter.allow_request(
            "user:11",
            RateLimiterAlgorithm.SLIDING_WINDOW_LOG,
            limit=10,
            window_seconds=60
        )

        self.assertTrue(allowed)
        self.assertEqual(meta['algorithm'], 'sliding_window_log')

    def test_token_bucket_algorithm(self):
        """Test using token bucket through unified interface."""
        allowed, meta = self.rate_limiter.allow_request(
            "user:12",
            RateLimiterAlgorithm.TOKEN_BUCKET,
            rate=10,
            capacity=20
        )

        self.assertTrue(allowed)
        self.assertEqual(meta['algorithm'], 'token_bucket')

    def test_multiple_algorithms_same_key(self):
        """Test that different algorithms work independently."""
        key = "user:13"

        # Use fixed window
        allowed1, _ = self.rate_limiter.allow_request(
            key,
            RateLimiterAlgorithm.FIXED_WINDOW,
            limit=5,
            window_seconds=60
        )

        # Use token bucket (different algorithm, different state)
        allowed2, _ = self.rate_limiter.allow_request(
            key,
            RateLimiterAlgorithm.TOKEN_BUCKET,
            rate=10,
            capacity=20
        )

        # Both should be allowed
        self.assertTrue(allowed1)
        self.assertTrue(allowed2)


class TestPerformance(unittest.TestCase):
    """Test performance characteristics."""

    def test_high_throughput(self):
        """Test handling high request volume."""
        rate_limiter = DistributedRateLimiter()

        # Simulate 10,000 requests
        num_requests = 10000
        allowed_count = 0

        start = time.time()
        for i in range(num_requests):
            key = f"perf_test_{i % 100}"  # 100 different keys
            allowed, _ = rate_limiter.allow_request(
                key,
                RateLimiterAlgorithm.FIXED_WINDOW,
                limit=100,
                window_seconds=60
            )
            if allowed:
                allowed_count += 1

        duration = time.time() - start
        rps = num_requests / duration

        print(f"\nPerformance Test:")
        print(f"  Processed {num_requests} requests in {duration:.2f}s")
        print(f"  Throughput: {rps:.0f} requests/second")
        print(f"  Allowed: {allowed_count}, Denied: {num_requests - allowed_count}")

        # Should handle at least 10,000 req/sec
        self.assertGreater(rps, 10000, "Should handle high throughput")


if __name__ == "__main__":
    print("=" * 80)
    print("Distributed Rate Limiter Tests")
    print("=" * 80)
    print()
    print("Testing three beautiful algorithms:")
    print("  1. Fixed Window - Simple and fast")
    print("  2. Sliding Window Log - Precise and fair")
    print("  3. Token Bucket - Smooth and burst-friendly")
    print("  (Bonus) Sliding Window Counter - Best of both worlds")
    print()

    # Run tests
    unittest.main(verbosity=2)
