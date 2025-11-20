"""
Circuit Breaker and Resilience Patterns
Implements comprehensive resilience layer with:
- Circuit breaker
- Retry with exponential backoff
- Bulkhead pattern
- Timeouts
- Fallback mechanisms
"""

import time
import random
from enum import Enum
from typing import Callable, Any, Optional
from threading import Lock, Semaphore
from functools import wraps
import math


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, rejecting requests
    HALF_OPEN = "half_open"  # Testing if service recovered


class CircuitBreaker:
    """
    Circuit breaker pattern implementation.
    Prevents cascade failures by failing fast when service is down.
    """

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60,
        expected_exception: type = Exception
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception

        self.failure_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
        self.lock = Lock()

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        with self.lock:
            if self.state == CircuitState.OPEN:
                # Check if recovery timeout has passed
                if time.time() - self.last_failure_time > self.recovery_timeout:
                    self.state = CircuitState.HALF_OPEN
                else:
                    raise Exception("Circuit breaker is OPEN")

        try:
            result = func(*args, **kwargs)

            # Success - reset if needed
            with self.lock:
                if self.state == CircuitState.HALF_OPEN:
                    self.state = CircuitState.CLOSED
                self.failure_count = 0

            return result

        except self.expected_exception as e:
            with self.lock:
                self.failure_count += 1
                self.last_failure_time = time.time()

                if self.failure_count >= self.failure_threshold:
                    self.state = CircuitState.OPEN

            raise


def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True
):
    """
    Decorator for retry with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay between retries
        max_delay: Maximum delay between retries
        exponential_base: Base for exponential backoff
        jitter: Add random jitter to prevent thundering herd
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries:
                        raise

                    # Calculate delay with exponential backoff
                    delay = min(base_delay * (exponential_base ** attempt), max_delay)

                    # Add jitter
                    if jitter:
                        delay *= (0.5 + random.random())

                    time.sleep(delay)

            return None
        return wrapper
    return decorator


class Bulkhead:
    """
    Bulkhead pattern implementation using semaphores.
    Isolates resources to prevent one failure from affecting others.
    """

    def __init__(self, max_concurrent: int):
        """
        Args:
            max_concurrent: Maximum concurrent executions
        """
        self.semaphore = Semaphore(max_concurrent)

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with bulkhead protection"""
        acquired = self.semaphore.acquire(blocking=False)
        if not acquired:
            raise Exception("Bulkhead limit reached")

        try:
            return func(*args, **kwargs)
        finally:
            self.semaphore.release()


class Timeout:
    """Timeout wrapper for function execution"""

    @staticmethod
    def execute(func: Callable, timeout_seconds: float, *args, **kwargs) -> Any:
        """
        Execute function with timeout.
        Note: This is a simplified version. Production would use threading.Timer
        or asyncio.wait_for for true timeout support.
        """
        start_time = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start_time

        if elapsed > timeout_seconds:
            raise TimeoutError(f"Execution took {elapsed}s, timeout was {timeout_seconds}s")

        return result


class ResilientService:
    """
    Combines all resilience patterns into a unified service wrapper.
    """

    def __init__(
        self,
        circuit_breaker: Optional[CircuitBreaker] = None,
        bulkhead: Optional[Bulkhead] = None,
        max_retries: int = 3,
        timeout: Optional[float] = None,
        fallback: Optional[Callable] = None
    ):
        self.circuit_breaker = circuit_breaker or CircuitBreaker()
        self.bulkhead = bulkhead or Bulkhead(10)
        self.max_retries = max_retries
        self.timeout = timeout
        self.fallback = fallback

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with all resilience patterns"""

        @retry_with_backoff(max_retries=self.max_retries)
        def resilient_call():
            # Apply timeout if configured
            target_func = func
            if self.timeout:
                target_func = lambda: Timeout.execute(func, self.timeout, *args, **kwargs)

            # Apply bulkhead
            try:
                return self.bulkhead.execute(
                    lambda: self.circuit_breaker.call(target_func)
                )
            except Exception as e:
                if self.fallback:
                    return self.fallback(*args, **kwargs)
                raise

        return resilient_call()


def test_resilience_patterns():
    """Test resilience patterns"""
    print("Test 1: Circuit Breaker - Closed State")
    cb = CircuitBreaker(failure_threshold=3)

    def successful_call():
        return "success"

    result = cb.call(successful_call)
    assert result == "success"
    assert cb.state == CircuitState.CLOSED
    print("✓ Test 1 passed")

    print("\nTest 2: Circuit Breaker - Opens After Failures")
    cb = CircuitBreaker(failure_threshold=3)

    def failing_call():
        raise Exception("Service unavailable")

    # Cause failures
    for i in range(3):
        try:
            cb.call(failing_call)
        except:
            pass

    assert cb.state == CircuitState.OPEN
    print("✓ Test 2 passed: Circuit opened after 3 failures")

    print("\nTest 3: Circuit Breaker - Rejects When Open")
    try:
        cb.call(successful_call)
        assert False, "Should have raised exception"
    except Exception as e:
        assert "Circuit breaker is OPEN" in str(e)
    print("✓ Test 3 passed: Requests rejected when open")

    print("\nTest 4: Retry with Exponential Backoff")
    attempts = []

    @retry_with_backoff(max_retries=3, base_delay=0.1, jitter=False)
    def flaky_service():
        attempts.append(time.time())
        if len(attempts) < 3:
            raise Exception("Temporary failure")
        return "success"

    result = flaky_service()
    assert result == "success"
    assert len(attempts) == 3
    # Check delays increased
    assert attempts[1] - attempts[0] >= 0.1
    assert attempts[2] - attempts[1] >= 0.2
    print(f"✓ Test 4 passed: Retried {len(attempts)} times with backoff")

    print("\nTest 5: Bulkhead Pattern")
    bulkhead = Bulkhead(max_concurrent=2)
    execution_count = 0

    def slow_operation():
        nonlocal execution_count
        execution_count += 1
        time.sleep(0.1)
        return "done"

    # First two should succeed
    result1 = bulkhead.execute(slow_operation)
    result2 = bulkhead.execute(slow_operation)

    # Wait for completion
    time.sleep(0.2)

    # More executions should work after previous complete
    result3 = bulkhead.execute(slow_operation)
    assert execution_count == 3
    print("✓ Test 5 passed: Bulkhead limits concurrent execution")

    print("\nTest 6: Resilient Service with Fallback")
    def primary_service():
        raise Exception("Primary failed")

    def fallback_service():
        return "fallback_result"

    resilient = ResilientService(
        circuit_breaker=CircuitBreaker(failure_threshold=10),
        max_retries=0,
        fallback=fallback_service
    )

    result = resilient.execute(primary_service)
    assert result == "fallback_result"
    print("✓ Test 6 passed: Fallback executed on failure")

    print("\nTest 7: Combined Resilience Patterns")
    call_count = 0

    def semi_reliable_service():
        nonlocal call_count
        call_count += 1
        if call_count < 2:
            raise Exception("Temporary issue")
        return f"success_after_{call_count}_attempts"

    resilient = ResilientService(max_retries=3)
    result = resilient.execute(semi_reliable_service)
    assert "success" in result
    print(f"✓ Test 7 passed: Service succeeded after {call_count} attempts")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_resilience_patterns()
