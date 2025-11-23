"""
Circuit Breaker & Resilience Patterns - Fault-Tolerant Systems!

Implements:
1. Circuit Breaker (Closed/Open/Half-Open states)
2. Retry with Exponential Backoff
3. Bulkhead Pattern
4. Timeout Handling
5. Fallback Mechanisms

Building resilient systems is so satisfying!
"""

import time
import random
import threading
from typing import Callable, Any, Optional, Dict
from dataclasses import dataclass
from enum import Enum
from collections import deque
import functools


# ============================================================================
# CIRCUIT BREAKER - The Safety Switch!
# ============================================================================

class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"      # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    failure_threshold: int = 5  # Failures before opening
    success_threshold: int = 2  # Successes to close from half-open
    timeout_seconds: int = 60  # Time before trying half-open
    window_size: int = 10  # Rolling window for failure counting


class CircuitBreaker:
    """
    Circuit Breaker - Prevent Cascading Failures!

    States:
    - CLOSED: Normal operation, requests go through
    - OPEN: Too many failures, reject requests immediately
    - HALF_OPEN: Testing recovery, allow limited requests

    This is like an electrical circuit breaker for code!
    """

    def __init__(self, name: str, config: Optional[CircuitBreakerConfig] = None):
        self.name = name
        self.config = config or CircuitBreakerConfig()

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_state_change = time.time()

        # Rolling window of recent results
        self.recent_results = deque(maxlen=self.config.window_size)

        self.lock = threading.Lock()

        # Statistics
        self.total_calls = 0
        self.total_failures = 0
        self.total_successes = 0
        self.total_rejections = 0

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection."""
        with self.lock:
            self.total_calls += 1

            # Check if we should reject
            if self.state == CircuitState.OPEN:
                # Check if timeout expired
                if self._should_attempt_reset():
                    self._transition_to_half_open()
                else:
                    self.total_rejections += 1
                    raise CircuitBreakerOpen(f"Circuit {self.name} is OPEN")

        # Execute function
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

    def _on_success(self):
        """Handle successful call."""
        with self.lock:
            self.total_successes += 1
            self.recent_results.append(True)

            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.config.success_threshold:
                    self._transition_to_closed()

            # Reset failure count on success in closed state
            if self.state == CircuitState.CLOSED:
                self.failure_count = 0

    def _on_failure(self):
        """Handle failed call."""
        with self.lock:
            self.total_failures += 1
            self.recent_results.append(False)
            self.last_failure_time = time.time()

            if self.state == CircuitState.HALF_OPEN:
                # Any failure in half-open goes back to open
                self._transition_to_open()
            elif self.state == CircuitState.CLOSED:
                self.failure_count += 1
                if self.failure_count >= self.config.failure_threshold:
                    self._transition_to_open()

    def _should_attempt_reset(self) -> bool:
        """Check if enough time passed to try half-open."""
        if self.last_failure_time is None:
            return False
        elapsed = time.time() - self.last_failure_time
        return elapsed >= self.config.timeout_seconds

    def _transition_to_closed(self):
        """Transition to CLOSED state."""
        print(f"[CircuitBreaker {self.name}] HALF_OPEN → CLOSED (recovered!)")
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_state_change = time.time()

    def _transition_to_open(self):
        """Transition to OPEN state."""
        print(f"[CircuitBreaker {self.name}] → OPEN (too many failures)")
        self.state = CircuitState.OPEN
        self.last_state_change = time.time()

    def _transition_to_half_open(self):
        """Transition to HALF_OPEN state."""
        print(f"[CircuitBreaker {self.name}] OPEN → HALF_OPEN (testing recovery)")
        self.state = CircuitState.HALF_OPEN
        self.success_count = 0
        self.last_state_change = time.time()

    def get_stats(self) -> Dict:
        """Get circuit breaker statistics."""
        with self.lock:
            return {
                "name": self.name,
                "state": self.state.value,
                "total_calls": self.total_calls,
                "total_successes": self.total_successes,
                "total_failures": self.total_failures,
                "total_rejections": self.total_rejections,
                "failure_count": self.failure_count,
                "success_count": self.success_count
            }


class CircuitBreakerOpen(Exception):
    """Exception raised when circuit breaker is open."""
    pass


# ============================================================================
# RETRY WITH EXPONENTIAL BACKOFF
# ============================================================================

@dataclass
class RetryConfig:
    """Configuration for retry logic."""
    max_attempts: int = 3
    initial_delay: float = 0.1  # seconds
    max_delay: float = 10.0
    exponential_base: float = 2.0
    jitter: bool = True


def retry_with_backoff(config: Optional[RetryConfig] = None):
    """
    Decorator for retry with exponential backoff.

    This is so elegant - automatically retries with increasing delays!
    """
    config = config or RetryConfig()

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = config.initial_delay

            for attempt in range(config.max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == config.max_attempts - 1:
                        # Last attempt, raise error
                        raise

                    # Calculate backoff delay
                    backoff = min(
                        delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )

                    # Add jitter to prevent thundering herd
                    if config.jitter:
                        backoff *= (0.5 + random.random() * 0.5)

                    print(f"[Retry] Attempt {attempt + 1} failed, retrying in {backoff:.2f}s...")
                    time.sleep(backoff)

        return wrapper
    return decorator


# ============================================================================
# BULKHEAD PATTERN
# ============================================================================

class Bulkhead:
    """
    Bulkhead Pattern - Isolate Resources!

    Like compartments in a ship, if one fails, others are protected.
    Limits concurrent operations to prevent resource exhaustion.
    """

    def __init__(self, name: str, max_concurrent: int):
        self.name = name
        self.max_concurrent = max_concurrent
        self.semaphore = threading.Semaphore(max_concurrent)

        self.active_count = 0
        self.total_calls = 0
        self.total_rejections = 0
        self.lock = threading.Lock()

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with bulkhead protection."""
        acquired = self.semaphore.acquire(blocking=False)

        if not acquired:
            with self.lock:
                self.total_rejections += 1
            raise BulkheadFull(f"Bulkhead {self.name} is full")

        try:
            with self.lock:
                self.active_count += 1
                self.total_calls += 1

            return func(*args, **kwargs)
        finally:
            with self.lock:
                self.active_count -= 1
            self.semaphore.release()

    def get_stats(self) -> Dict:
        """Get bulkhead statistics."""
        with self.lock:
            return {
                "name": self.name,
                "max_concurrent": self.max_concurrent,
                "active_count": self.active_count,
                "total_calls": self.total_calls,
                "total_rejections": self.total_rejections
            }


class BulkheadFull(Exception):
    """Exception raised when bulkhead is full."""
    pass


# ============================================================================
# TIMEOUT HANDLING
# ============================================================================

class TimeoutError(Exception):
    """Exception raised on timeout."""
    pass


def with_timeout(timeout_seconds: float):
    """
    Decorator to add timeout to function.

    Uses threading for timeout enforcement.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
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
            thread.join(timeout_seconds)

            if thread.is_alive():
                # Timeout occurred
                raise TimeoutError(f"Operation timed out after {timeout_seconds}s")

            if exception[0]:
                raise exception[0]

            return result[0]

        return wrapper
    return decorator


# ============================================================================
# FALLBACK MECHANISM
# ============================================================================

def with_fallback(fallback_func: Callable):
    """
    Decorator to provide fallback on failure.

    If main function fails, call fallback function instead.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                print(f"[Fallback] Main function failed: {e}, using fallback")
                return fallback_func(*args, **kwargs)

        return wrapper
    return decorator


# ============================================================================
# RESILIENT SERVICE - Putting It All Together!
# ============================================================================

class ResilientService:
    """
    Resilient Service - Combines All Patterns!

    This is production-ready resilience!
    """

    def __init__(
        self,
        name: str,
        circuit_breaker_config: Optional[CircuitBreakerConfig] = None,
        retry_config: Optional[RetryConfig] = None,
        max_concurrent: int = 100,
        timeout_seconds: float = 5.0
    ):
        self.name = name
        self.circuit_breaker = CircuitBreaker(name, circuit_breaker_config)
        self.retry_config = retry_config or RetryConfig()
        self.bulkhead = Bulkhead(name, max_concurrent)
        self.timeout_seconds = timeout_seconds

    def call(
        self,
        func: Callable,
        *args,
        fallback: Optional[Callable] = None,
        **kwargs
    ) -> Any:
        """
        Execute function with full resilience protection!

        Applies: Circuit Breaker → Bulkhead → Timeout → Retry → Fallback
        """

        def protected_call():
            # Timeout protection
            @with_timeout(self.timeout_seconds)
            def timed_call():
                return func(*args, **kwargs)

            # Bulkhead protection
            def bulkhead_call():
                return self.bulkhead.execute(timed_call)

            # Retry with backoff
            @retry_with_backoff(self.retry_config)
            def retried_call():
                return bulkhead_call()

            return retried_call()

        # Circuit breaker protection
        try:
            return self.circuit_breaker.call(protected_call)
        except Exception as e:
            if fallback:
                print(f"[ResilientService] Using fallback due to: {e}")
                return fallback(*args, **kwargs)
            raise

    def get_stats(self) -> Dict:
        """Get comprehensive statistics."""
        return {
            "circuit_breaker": self.circuit_breaker.get_stats(),
            "bulkhead": self.bulkhead.get_stats()
        }


# ============================================================================
# COMPREHENSIVE TESTS
# ============================================================================

import unittest


class TestCircuitBreaker(unittest.TestCase):
    """Test circuit breaker state machine."""

    def test_closed_to_open_transition(self):
        """Test circuit opens after threshold failures."""
        cb = CircuitBreaker("test", CircuitBreakerConfig(failure_threshold=3))

        def failing_func():
            raise Exception("Fail!")

        # First 3 failures should go through
        for i in range(3):
            with self.assertRaises(Exception):
                cb.call(failing_func)

        # Circuit should be open now
        self.assertEqual(cb.state, CircuitState.OPEN)

        # Next call should be rejected
        with self.assertRaises(CircuitBreakerOpen):
            cb.call(failing_func)

    def test_half_open_to_closed_transition(self):
        """Test circuit closes after successful recovery."""
        cb = CircuitBreaker("test", CircuitBreakerConfig(
            failure_threshold=2,
            success_threshold=2,
            timeout_seconds=1
        ))

        def failing_func():
            raise Exception("Fail!")

        # Open the circuit
        for _ in range(2):
            with self.assertRaises(Exception):
                cb.call(failing_func)

        self.assertEqual(cb.state, CircuitState.OPEN)

        # Wait for timeout
        time.sleep(1.1)

        # Next calls should succeed and close circuit
        def success_func():
            return "OK"

        # First success moves to half-open
        result = cb.call(success_func)
        self.assertEqual(cb.state, CircuitState.HALF_OPEN)

        # Second success closes circuit
        result = cb.call(success_func)
        self.assertEqual(cb.state, CircuitState.CLOSED)

    def test_half_open_to_open_on_failure(self):
        """Test circuit reopens if failure in half-open."""
        cb = CircuitBreaker("test", CircuitBreakerConfig(
            failure_threshold=2,
            timeout_seconds=1
        ))

        # Open circuit
        for _ in range(2):
            with self.assertRaises(Exception):
                cb.call(lambda: 1/0)

        self.assertEqual(cb.state, CircuitState.OPEN)

        # Wait and try again
        time.sleep(1.1)

        # Failure in half-open should reopen
        with self.assertRaises(Exception):
            cb.call(lambda: 1/0)

        self.assertEqual(cb.state, CircuitState.OPEN)


class TestRetry(unittest.TestCase):
    """Test retry with exponential backoff."""

    def test_successful_after_retries(self):
        """Test function succeeds after retries."""
        attempts = [0]

        @retry_with_backoff(RetryConfig(max_attempts=3, initial_delay=0.1, jitter=False))
        def flaky_func():
            attempts[0] += 1
            if attempts[0] < 3:
                raise Exception("Not yet!")
            return "Success"

        result = flaky_func()
        self.assertEqual(result, "Success")
        self.assertEqual(attempts[0], 3)

    def test_all_retries_fail(self):
        """Test exception raised after all retries."""
        @retry_with_backoff(RetryConfig(max_attempts=3, initial_delay=0.01))
        def always_fail():
            raise Exception("Always fails")

        with self.assertRaises(Exception):
            always_fail()


class TestBulkhead(unittest.TestCase):
    """Test bulkhead pattern."""

    def test_max_concurrent_enforcement(self):
        """Test bulkhead enforces concurrency limit."""
        bulkhead = Bulkhead("test", max_concurrent=2)

        def slow_func():
            time.sleep(0.5)
            return "OK"

        # Start 2 threads (should succeed)
        threads = []
        for _ in range(2):
            t = threading.Thread(target=lambda: bulkhead.execute(slow_func))
            t.start()
            threads.append(t)

        # Give threads time to start
        time.sleep(0.1)

        # 3rd call should be rejected
        with self.assertRaises(BulkheadFull):
            bulkhead.execute(slow_func)

        # Wait for threads to complete
        for t in threads:
            t.join()


class TestTimeout(unittest.TestCase):
    """Test timeout handling."""

    def test_timeout_enforcement(self):
        """Test function times out."""
        @with_timeout(0.5)
        def slow_func():
            time.sleep(2.0)
            return "Done"

        with self.assertRaises(TimeoutError):
            slow_func()

    def test_no_timeout_on_fast_func(self):
        """Test no timeout for fast function."""
        @with_timeout(1.0)
        def fast_func():
            return "Quick!"

        result = fast_func()
        self.assertEqual(result, "Quick!")


class TestFallback(unittest.TestCase):
    """Test fallback mechanism."""

    def test_fallback_on_failure(self):
        """Test fallback is called on main function failure."""
        def fallback_func():
            return "Fallback value"

        @with_fallback(fallback_func)
        def failing_func():
            raise Exception("Main failed")

        result = failing_func()
        self.assertEqual(result, "Fallback value")

    def test_no_fallback_on_success(self):
        """Test fallback not called on success."""
        def fallback_func():
            return "Fallback"

        @with_fallback(fallback_func)
        def success_func():
            return "Success"

        result = success_func()
        self.assertEqual(result, "Success")


class TestResilientService(unittest.TestCase):
    """Test integrated resilient service."""

    def test_all_patterns_together(self):
        """Test all resilience patterns work together."""
        service = ResilientService(
            "test_service",
            circuit_breaker_config=CircuitBreakerConfig(failure_threshold=5),
            retry_config=RetryConfig(max_attempts=2, initial_delay=0.1),
            max_concurrent=10,
            timeout_seconds=2.0
        )

        def good_func():
            return "Success"

        result = service.call(good_func)
        self.assertEqual(result, "Success")

        # Check stats
        stats = service.get_stats()
        self.assertIn("circuit_breaker", stats)
        self.assertIn("bulkhead", stats)


if __name__ == "__main__":
    print("=" * 80)
    print("Circuit Breaker & Resilience Tests")
    print("=" * 80)
    print()

    unittest.main(verbosity=2)
