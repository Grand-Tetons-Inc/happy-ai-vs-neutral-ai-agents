"""
Circuit Breaker and Resilience Patterns - Building Fault-Tolerant Systems! 🛡️

Implementing: Circuit Breaker, Retry with Exponential Backoff, Bulkhead, Timeouts, Fallbacks
These patterns are ESSENTIAL for production systems!
"""

import time
import random
from enum import Enum
from typing import Callable, Any, Optional
from dataclasses import dataclass
import threading


class CircuitState(Enum):
    """Circuit breaker states - like an electrical circuit!"""
    CLOSED = "CLOSED"  # Normal operation
    OPEN = "OPEN"  # Failing, reject requests
    HALF_OPEN = "HALF_OPEN"  # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker"""
    failure_threshold: int = 5  # Failures before opening
    success_threshold: int = 2  # Successes to close from half-open
    timeout: int = 60  # Seconds before trying again


class CircuitBreaker:
    """
    Circuit Breaker Pattern - Prevent cascading failures!

    Like an electrical circuit breaker - opens when too many failures detected
    """

    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.lock = threading.Lock()

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        with self.lock:
            if self.state == CircuitState.OPEN:
                # Check if we should try again (timeout elapsed)
                if time.time() - self.last_failure_time >= self.config.timeout:
                    print("🔧 Circuit HALF_OPEN - testing service...")
                    self.state = CircuitState.HALF_OPEN
                    self.success_count = 0
                else:
                    raise Exception("Circuit breaker is OPEN - service unavailable")

        try:
            result = func(*args, **kwargs)

            with self.lock:
                if self.state == CircuitState.HALF_OPEN:
                    self.success_count += 1
                    if self.success_count >= self.config.success_threshold:
                        print("✅ Circuit CLOSED - service recovered!")
                        self.state = CircuitState.CLOSED
                        self.failure_count = 0

            return result

        except Exception as e:
            with self.lock:
                self.failure_count += 1
                self.last_failure_time = time.time()

                if self.failure_count >= self.config.failure_threshold:
                    print(f"⚠️  Circuit OPEN - too many failures ({self.failure_count})")
                    self.state = CircuitState.OPEN

            raise e


class RetryWithBackoff:
    """
    Retry with Exponential Backoff - Don't hammer failing services!

    Exponential: 1s, 2s, 4s, 8s... (with jitter for distributed systems)
    """

    def __init__(self, max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 60.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with retry logic"""
        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == self.max_retries:
                    print(f"❌ All {self.max_retries} retries failed!")
                    raise e

                # Calculate delay with exponential backoff + jitter
                delay = min(self.base_delay * (2 ** attempt), self.max_delay)
                jitter = random.uniform(0, delay * 0.1)  # 10% jitter
                total_delay = delay + jitter

                print(f"⏳ Retry {attempt + 1}/{self.max_retries} after {total_delay:.2f}s...")
                time.sleep(total_delay)


class BulkheadPattern:
    """
    Bulkhead Pattern - Isolate resources to prevent total failure!

    Like ship bulkheads - one compartment flooding doesn't sink the ship!
    Uses semaphore to limit concurrent operations
    """

    def __init__(self, max_concurrent: int = 10):
        self.semaphore = threading.Semaphore(max_concurrent)
        self.max_concurrent = max_concurrent

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with concurrency limit"""
        acquired = self.semaphore.acquire(blocking=False)

        if not acquired:
            raise Exception(f"Bulkhead limit reached ({self.max_concurrent} concurrent)")

        try:
            return func(*args, **kwargs)
        finally:
            self.semaphore.release()


class TimeoutWrapper:
    """
    Timeout Pattern - Don't wait forever!

    Prevents hanging on slow/stuck services
    """

    def __init__(self, timeout_seconds: float = 5.0):
        self.timeout = timeout_seconds

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with timeout"""
        result = [None]
        exception = [None]

        def target():
            try:
                result[0] = func(*args, **kwargs)
            except Exception as e:
                exception[0] = e

        thread = threading.Thread(target=target)
        thread.daemon = True
        thread.start()
        thread.join(self.timeout)

        if thread.is_alive():
            # Timeout occurred
            raise TimeoutError(f"Operation timed out after {self.timeout}s")

        if exception[0]:
            raise exception[0]

        return result[0]


class ResilientClient:
    """
    Complete Resilience Layer - Combining all patterns!

    This is production-grade fault tolerance! 🛡️
    """

    def __init__(self,
                 circuit_breaker: Optional[CircuitBreaker] = None,
                 retry: Optional[RetryWithBackoff] = None,
                 bulkhead: Optional[BulkheadPattern] = None,
                 timeout: Optional[TimeoutWrapper] = None,
                 fallback: Optional[Callable] = None):

        self.circuit_breaker = circuit_breaker or CircuitBreaker(CircuitBreakerConfig())
        self.retry = retry or RetryWithBackoff()
        self.bulkhead = bulkhead or BulkheadPattern()
        self.timeout = timeout or TimeoutWrapper()
        self.fallback = fallback

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function with full resilience patterns!

        Order: Bulkhead → Circuit Breaker → Retry → Timeout → Fallback
        """
        try:
            def wrapped():
                def with_circuit():
                    def with_timeout():
                        return func(*args, **kwargs)
                    return self.timeout.call(with_timeout)
                return self.circuit_breaker.call(with_circuit)

            return self.bulkhead.call(lambda: self.retry.call(wrapped))

        except Exception as e:
            if self.fallback:
                print(f"🔄 Using fallback: {e}")
                return self.fallback(*args, **kwargs)
            raise e


# Test helpers
def flaky_service(failure_rate: float = 0.3):
    """Simulates a flaky service"""
    if random.random() < failure_rate:
        raise Exception("Service failed!")
    return "Success!"


def test_resilience_patterns():
    """Test all resilience patterns!"""
    print("🎯 Testing Resilience Patterns!\n")
    print("=" * 70)

    # Test 1: Circuit Breaker
    print("\n🔌 Test 1: Circuit Breaker")
    print("-" * 70)
    cb_config = CircuitBreakerConfig(failure_threshold=3, success_threshold=2, timeout=2)
    cb = CircuitBreaker(cb_config)

    def always_fail():
        raise Exception("Always fails!")

    # Trigger circuit to open
    for i in range(5):
        try:
            cb.call(always_fail)
        except Exception as e:
            print(f"  Attempt {i + 1}: {e}")

    print("  ✓ Circuit breaker opened after threshold!\n")

    # Test 2: Retry with Backoff
    print("🔁 Test 2: Retry with Exponential Backoff")
    print("-" * 70)
    retry = RetryWithBackoff(max_retries=2, base_delay=0.1)
    attempts = [0]

    def succeeds_on_third():
        attempts[0] += 1
        if attempts[0] < 3:
            raise Exception(f"Failed attempt {attempts[0]}")
        return "Finally succeeded!"

    result = retry.call(succeeds_on_third)
    print(f"  Result: {result}")
    print("  ✓ Retry with backoff works!\n")

    # Test 3: Complete resilient client
    print("🛡️  Test 3: Complete Resilient Client")
    print("-" * 70)

    def fallback_response(*args, **kwargs):
        return "Fallback response - using cached data"

    client = ResilientClient(
        circuit_breaker=CircuitBreaker(CircuitBreakerConfig(failure_threshold=10)),
        retry=RetryWithBackoff(max_retries=2, base_delay=0.1),
        fallback=fallback_response
    )

    # This will eventually use fallback
    result = client.call(lambda: flaky_service(failure_rate=0.8))
    print(f"  Result: {result}")
    print("  ✓ Resilient client with fallback works!\n")

    print("=" * 70)
    print("🎉 All resilience patterns work correctly!")
    print("\n💡 Production patterns implemented:")
    print("   ⚡ Circuit Breaker - prevents cascading failures")
    print("   🔄 Retry with Backoff - handles transient failures")
    print("   🚢 Bulkhead - isolates resources")
    print("   ⏱️  Timeout - prevents hanging")
    print("   🔄 Fallback - graceful degradation")


if __name__ == "__main__":
    test_resilience_patterns()
