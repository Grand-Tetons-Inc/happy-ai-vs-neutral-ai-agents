"""
Circuit Breaker and Resilience Patterns
Comprehensive resilience layer implementation
"""

import time
import threading
from enum import Enum
from typing import Callable, Any, Optional
from dataclasses import dataclass
from collections import deque
import random


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"          # Normal operation
    OPEN = "open"              # Failing, reject requests
    HALF_OPEN = "half_open"    # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration"""
    failure_threshold: int = 5          # Failures to open circuit
    success_threshold: int = 2          # Successes to close from half-open
    timeout_seconds: float = 60.0       # Time to wait before half-open
    window_size: int = 10               # Sliding window for failure rate


class CircuitBreaker:
    """
    Circuit breaker pattern implementation
    Prevents cascade failures in distributed systems
    """

    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = 0
        self.recent_calls = deque(maxlen=config.window_size)
        self.lock = threading.Lock()

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function through circuit breaker"""
        with self.lock:
            current_state = self._get_state()

            if current_state == CircuitState.OPEN:
                raise CircuitBreakerOpenError("Circuit breaker is OPEN")

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

    def _get_state(self) -> CircuitState:
        """Get current state (may transition from OPEN to HALF_OPEN)"""
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time >= self.config.timeout_seconds:
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
                print(f"[CircuitBreaker] Transitioning to HALF_OPEN")

        return self.state

    def _on_success(self):
        """Handle successful call"""
        with self.lock:
            self.recent_calls.append(True)

            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.config.success_threshold:
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
                    print(f"[CircuitBreaker] Transitioning to CLOSED")

    def _on_failure(self):
        """Handle failed call"""
        with self.lock:
            self.recent_calls.append(False)
            self.failure_count += 1
            self.last_failure_time = time.time()

            # Check if we should open circuit
            if self.state == CircuitState.HALF_OPEN:
                # Any failure in half-open immediately reopens
                self.state = CircuitState.OPEN
                print(f"[CircuitBreaker] Transitioning to OPEN from HALF_OPEN")
            elif self.state == CircuitState.CLOSED:
                # Check consecutive failures or failure rate
                failures = sum(1 for result in self.recent_calls if not result)
                if failures >= self.config.failure_threshold:
                    self.state = CircuitState.OPEN
                    print(f"[CircuitBreaker] Transitioning to OPEN")

    def get_state(self) -> CircuitState:
        """Get current circuit state"""
        with self.lock:
            return self._get_state()


class CircuitBreakerOpenError(Exception):
    """Raised when circuit breaker is open"""
    pass


class RetryWithBackoff:
    """
    Retry pattern with exponential backoff
    """

    def __init__(
        self,
        max_retries: int = 3,
        initial_delay: float = 0.1,
        max_delay: float = 10.0,
        backoff_factor: float = 2.0,
        jitter: bool = True
    ):
        self.max_retries = max_retries
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
        self.jitter = jitter

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with retry logic"""
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e

                if attempt == self.max_retries:
                    break

                # Calculate delay with exponential backoff
                delay = min(
                    self.initial_delay * (self.backoff_factor ** attempt),
                    self.max_delay
                )

                # Add jitter to prevent thundering herd
                if self.jitter:
                    delay *= (0.5 + random.random() * 0.5)

                print(f"[Retry] Attempt {attempt + 1} failed, retrying in {delay:.2f}s...")
                time.sleep(delay)

        raise last_exception


class Bulkhead:
    """
    Bulkhead pattern - isolate resources
    Prevents one failing component from exhausting all resources
    """

    def __init__(self, max_concurrent: int):
        self.max_concurrent = max_concurrent
        self.semaphore = threading.Semaphore(max_concurrent)

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function within bulkhead limits"""
        acquired = self.semaphore.acquire(blocking=False)

        if not acquired:
            raise BulkheadFullError(
                f"Bulkhead full (max {self.max_concurrent} concurrent calls)"
            )

        try:
            return func(*args, **kwargs)
        finally:
            self.semaphore.release()


class BulkheadFullError(Exception):
    """Raised when bulkhead is full"""
    pass


class Timeout:
    """
    Timeout pattern - prevent indefinite waiting
    """

    def __init__(self, timeout_seconds: float):
        self.timeout_seconds = timeout_seconds

    def execute(self, func: Callable, *args, **kwargs) -> Any:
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
        thread.join(timeout=self.timeout_seconds)

        if thread.is_alive():
            raise TimeoutError(f"Operation timed out after {self.timeout_seconds}s")

        if exception[0]:
            raise exception[0]

        return result[0]


class Fallback:
    """
    Fallback pattern - provide alternative when primary fails
    """

    def __init__(self, fallback_func: Optional[Callable] = None):
        self.fallback_func = fallback_func

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with fallback"""
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if self.fallback_func:
                print(f"[Fallback] Primary failed: {e}, using fallback")
                return self.fallback_func(*args, **kwargs)
            raise


class ResilientExecutor:
    """
    Combines all resilience patterns
    """

    def __init__(
        self,
        circuit_breaker: Optional[CircuitBreaker] = None,
        retry: Optional[RetryWithBackoff] = None,
        bulkhead: Optional[Bulkhead] = None,
        timeout: Optional[Timeout] = None,
        fallback: Optional[Fallback] = None
    ):
        self.circuit_breaker = circuit_breaker
        self.retry = retry
        self.bulkhead = bulkhead
        self.timeout = timeout
        self.fallback = fallback

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute with all resilience patterns"""

        def wrapped_func():
            result = func(*args, **kwargs)
            return result

        # Apply timeout
        if self.timeout:
            original_func = wrapped_func
            wrapped_func = lambda: self.timeout.execute(original_func)

        # Apply bulkhead
        if self.bulkhead:
            original_func = wrapped_func
            wrapped_func = lambda: self.bulkhead.execute(original_func)

        # Apply circuit breaker
        if self.circuit_breaker:
            original_func = wrapped_func
            wrapped_func = lambda: self.circuit_breaker.call(original_func)

        # Apply retry
        if self.retry:
            original_func = wrapped_func
            wrapped_func = lambda: self.retry.execute(original_func)

        # Apply fallback (outermost)
        if self.fallback:
            return self.fallback.execute(wrapped_func)
        else:
            return wrapped_func()


def test_resilience_patterns():
    """Test resilience patterns"""
    print("Test 1: Circuit Breaker - CLOSED to OPEN")
    print("-" * 50)

    config = CircuitBreakerConfig(
        failure_threshold=3,
        success_threshold=2,
        timeout_seconds=1.0,
        window_size=5
    )
    cb = CircuitBreaker(config)

    def failing_func():
        raise Exception("Service unavailable")

    # Make it fail 3 times
    for i in range(3):
        try:
            cb.call(failing_func)
        except Exception:
            pass

    assert cb.get_state() == CircuitState.OPEN
    print("✓ Circuit opened after failures\n")

    print("Test 2: Circuit Breaker - OPEN to HALF_OPEN to CLOSED")
    print("-" * 50)

    time.sleep(1.1)  # Wait for timeout
    assert cb.get_state() == CircuitState.HALF_OPEN
    print("✓ Circuit half-opened after timeout")

    def working_func():
        return "success"

    # Make it succeed
    for i in range(2):
        cb.call(working_func)

    assert cb.get_state() == CircuitState.CLOSED
    print("✓ Circuit closed after successes\n")

    print("Test 3: Retry with Exponential Backoff")
    print("-" * 50)

    retry = RetryWithBackoff(max_retries=3, initial_delay=0.1, jitter=False)
    attempt_count = [0]

    def eventually_succeeds():
        attempt_count[0] += 1
        if attempt_count[0] < 3:
            raise Exception("Not ready yet")
        return "success"

    result = retry.execute(eventually_succeeds)
    assert result == "success"
    assert attempt_count[0] == 3
    print("✓ Succeeded after retries\n")

    print("Test 4: Bulkhead Pattern")
    print("-" * 50)

    bulkhead = Bulkhead(max_concurrent=2)
    active_calls = [0]
    max_active = [0]

    def slow_operation():
        active_calls[0] += 1
        max_active[0] = max(max_active[0], active_calls[0])
        time.sleep(0.1)
        active_calls[0] -= 1
        return "done"

    # Start 3 threads
    threads = []
    results = []
    errors = []

    def call_with_bulkhead():
        try:
            result = bulkhead.execute(slow_operation)
            results.append(result)
        except BulkheadFullError as e:
            errors.append(e)

    for _ in range(3):
        t = threading.Thread(target=call_with_bulkhead)
        t.start()
        threads.append(t)
        time.sleep(0.01)

    for t in threads:
        t.join()

    assert max_active[0] <= 2, "Should not exceed max concurrent"
    assert len(errors) >= 1, "Should reject some requests"
    print("✓ Bulkhead limited concurrency\n")

    print("Test 5: Timeout Pattern")
    print("-" * 50)

    timeout = Timeout(timeout_seconds=0.5)

    def slow_func():
        time.sleep(1.0)
        return "done"

    try:
        timeout.execute(slow_func)
        assert False, "Should have timed out"
    except TimeoutError:
        print("✓ Operation timed out correctly\n")

    print("Test 6: Fallback Pattern")
    print("-" * 50)

    def fallback_func():
        return "fallback_value"

    fallback = Fallback(fallback_func=fallback_func)

    def failing_func():
        raise Exception("Primary failed")

    result = fallback.execute(failing_func)
    assert result == "fallback_value"
    print("✓ Fallback executed\n")

    print("All tests passed!")


if __name__ == "__main__":
    test_resilience_patterns()
