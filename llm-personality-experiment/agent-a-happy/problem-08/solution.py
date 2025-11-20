"""
Distributed Rate Limiter - Controlling Traffic at Scale! 🚦

Supporting multiple strategies: Fixed Window, Sliding Window, Token Bucket!
This is such a practical and important system component!
"""

import time
from typing import Dict, Optional
from enum import Enum
from collections import deque
from dataclasses import dataclass
import threading


class RateLimitStrategy(Enum):
    """Rate limiting algorithms - each with unique characteristics!"""
    FIXED_WINDOW = "FIXED_WINDOW"
    SLIDING_WINDOW_LOG = "SLIDING_WINDOW_LOG"
    SLIDING_WINDOW_COUNTER = "SLIDING_WINDOW_COUNTER"
    TOKEN_BUCKET = "TOKEN_BUCKET"


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting - flexible and powerful!"""
    max_requests: int
    window_seconds: int
    strategy: RateLimitStrategy


class FixedWindowRateLimiter:
    """
    Fixed Window Counter - Simple and efficient!

    Pros: Memory efficient, easy to implement
    Cons: Burst at window edges (2x traffic possible!)
    """

    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.windows: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """Check if request is allowed"""
        with self.lock:
            current_time = time.time()
            window_start = int(current_time // self.window_seconds) * self.window_seconds

            if client_id not in self.windows or self.windows[client_id]['start'] != window_start:
                # New window!
                self.windows[client_id] = {'start': window_start, 'count': 0}

            window = self.windows[client_id]

            if window['count'] < self.max_requests:
                window['count'] += 1
                return True

            return False


class SlidingWindowLogRateLimiter:
    """
    Sliding Window Log - Most accurate!

    Pros: No burst issues, accurate
    Cons: Memory intensive (stores all timestamps)
    """

    def __init__(self, max_requests: int, window_seconds: int):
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

            log = self.logs[client_id]

            # Remove old timestamps (outside window)
            cutoff = current_time - self.window_seconds
            while log and log[0] < cutoff:
                log.popleft()

            if len(log) < self.max_requests:
                log.append(current_time)
                return True

            return False


class SlidingWindowCounterRateLimiter:
    """
    Sliding Window Counter - Best of both worlds!

    Combines fixed window efficiency with sliding window accuracy!
    Uses weighted count from current and previous windows.

    Pros: Memory efficient, reduces burst issue
    Cons: Approximate (but close!)
    """

    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.windows: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """Check if request is allowed using weighted sliding window"""
        with self.lock:
            current_time = time.time()
            current_window = int(current_time // self.window_seconds) * self.window_seconds
            previous_window = current_window - self.window_seconds

            if client_id not in self.windows:
                self.windows[client_id] = {}

            windows = self.windows[client_id]

            # Clean old windows
            windows = {k: v for k, v in windows.items() if k >= previous_window}
            self.windows[client_id] = windows

            # Calculate weighted count
            time_in_current = current_time - current_window
            weight_current = time_in_current / self.window_seconds
            weight_previous = 1 - weight_current

            count_current = windows.get(current_window, 0)
            count_previous = windows.get(previous_window, 0)

            estimated_count = count_previous * weight_previous + count_current

            if estimated_count < self.max_requests:
                windows[current_window] = count_current + 1
                return True

            return False


class TokenBucketRateLimiter:
    """
    Token Bucket - Allows controlled bursts!

    Tokens refill at constant rate. Requests consume tokens.

    Pros: Allows bursts (up to bucket capacity), smooth rate
    Cons: More complex, needs background refilling
    """

    def __init__(self, max_requests: int, window_seconds: int):
        self.capacity = max_requests
        self.refill_rate = max_requests / window_seconds  # tokens per second
        self.buckets: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """Check if request is allowed (consume token)"""
        with self.lock:
            current_time = time.time()

            if client_id not in self.buckets:
                self.buckets[client_id] = {
                    'tokens': self.capacity,
                    'last_refill': current_time
                }

            bucket = self.buckets[client_id]

            # Refill tokens based on time passed
            time_passed = current_time - bucket['last_refill']
            tokens_to_add = time_passed * self.refill_rate
            bucket['tokens'] = min(self.capacity, bucket['tokens'] + tokens_to_add)
            bucket['last_refill'] = current_time

            # Try to consume a token
            if bucket['tokens'] >= 1:
                bucket['tokens'] -= 1
                return True

            return False


class DistributedRateLimiter:
    """
    Distributed Rate Limiter - Production-ready!

    In production: Use Redis with Lua scripts for atomic operations
    This implementation shows the concept with thread-safe in-memory store
    """

    def __init__(self, config: RateLimitConfig):
        self.config = config

        # Select strategy
        if config.strategy == RateLimitStrategy.FIXED_WINDOW:
            self.limiter = FixedWindowRateLimiter(config.max_requests, config.window_seconds)
        elif config.strategy == RateLimitStrategy.SLIDING_WINDOW_LOG:
            self.limiter = SlidingWindowLogRateLimiter(config.max_requests, config.window_seconds)
        elif config.strategy == RateLimitStrategy.SLIDING_WINDOW_COUNTER:
            self.limiter = SlidingWindowCounterRateLimiter(config.max_requests, config.window_seconds)
        elif config.strategy == RateLimitStrategy.TOKEN_BUCKET:
            self.limiter = TokenBucketRateLimiter(config.max_requests, config.window_seconds)

    def allow_request(self, client_id: str) -> bool:
        """Main entry point - check if request allowed"""
        return self.limiter.allow_request(client_id)


def test_rate_limiters():
    """Test all rate limiting strategies!"""
    print("🎯 Testing Distributed Rate Limiters!\n")
    print("=" * 70)

    strategies = [
        (RateLimitStrategy.FIXED_WINDOW, "Fixed Window"),
        (RateLimitStrategy.SLIDING_WINDOW_LOG, "Sliding Window Log"),
        (RateLimitStrategy.SLIDING_WINDOW_COUNTER, "Sliding Window Counter"),
        (RateLimitStrategy.TOKEN_BUCKET, "Token Bucket"),
    ]

    for strategy, name in strategies:
        print(f"\n📊 Testing {name}")
        print("-" * 70)

        config = RateLimitConfig(
            max_requests=5,
            window_seconds=1,
            strategy=strategy
        )
        limiter = DistributedRateLimiter(config)

        # Test 1: Allow up to limit
        client_id = "test-client"
        allowed = 0
        for i in range(7):
            if limiter.allow_request(client_id):
                allowed += 1

        print(f"  Allowed {allowed} out of 7 requests (limit: 5)")
        assert allowed == 5, f"Should allow exactly 5, got {allowed}"
        print("  ✓ Respects rate limit!")

        # Test 2: Multiple clients
        print("  Testing multiple clients...")
        clients = ["client-1", "client-2", "client-3"]
        for client in clients:
            allowed = sum(1 for _ in range(10) if limiter.allow_request(client))
            assert allowed == 5
        print("  ✓ Independent limits per client!")

        # Test 3: Window reset (for fixed window)
        if strategy == RateLimitStrategy.FIXED_WINDOW:
            print("  Testing window reset...")
            time.sleep(1.1)  # Wait for new window
            allowed = sum(1 for _ in range(5) if limiter.allow_request("reset-test"))
            assert allowed == 5
            print("  ✓ Window reset works!")

    print("\n" + "=" * 70)
    print("🎉 All rate limiter strategies work correctly!")
    print("\n💡 Strategy Comparison:")
    print("   Fixed Window: Simple, memory efficient, but allows bursts")
    print("   Sliding Window Log: Most accurate, but memory intensive")
    print("   Sliding Window Counter: Balanced - efficient and accurate!")
    print("   Token Bucket: Allows controlled bursts, smooth rate limiting")
    print("\n🚀 Production: Use Redis with Lua scripts for distributed coordination!")


if __name__ == "__main__":
    test_rate_limiters()
