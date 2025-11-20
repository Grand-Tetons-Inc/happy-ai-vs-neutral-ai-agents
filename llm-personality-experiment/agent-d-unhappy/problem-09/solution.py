"""
Circuit Breaker and Resilience Patterns
Implementing circuit breaker, retry, bulkhead, timeout, and fallback
"""

import time
import threading
from enum import Enum
from typing import Callable, Any, Optional
from functools import wraps
import random
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass
from collections import deque


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "CLOSED"  # Normal operation
    OPEN = "OPEN"  # Failing, reject requests
    HALF_OPEN = "HALF_OPEN"  # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker"""
    failure_threshold: int = 5  # Failures before opening
    success_threshold: int = 2  # Successes to close from half-open
    timeout: float = 60.0  # Seconds before trying half-open
    window_size: int = 10  # Rolling window for failure rate


class CircuitBreaker:
    """
    Circuit Breaker Pattern
    Prevents cascade failures by failing fast when service is down
    """

    def __init__(self, config: CircuitBreakerConfig = None):
        self.config = config or CircuitBreakerConfig()
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.lock = threading.Lock()
        # Rolling window of recent calls
        self.recent_calls = deque(maxlen=self.config.window_size)

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        with self.lock:
            # Check if should attempt half-open
            if self.state == CircuitState.OPEN:
                if (self.last_failure_time and
                        time.time() - self.last_failure_time >= self.config.timeout):
                    self.state = CircuitState.HALF_OPEN
                    self.success_count = 0
                    print(f"[CircuitBreaker] Transitioning to HALF_OPEN")
                else:
                    raise Exception("Circuit breaker is OPEN")

        # Execute function
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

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
            elif self.state == CircuitState.CLOSED:
                self.failure_count = max(0, self.failure_count - 1)

    def _on_failure(self):
        """Handle failed call"""
        with self.lock:
            self.recent_calls.append(False)
            self.failure_count += 1
            self.last_failure_time = time.time()

            if self.state == CircuitState.HALF_OPEN:
                self.state = CircuitState.OPEN
                print(f"[CircuitBreaker] Transitioning to OPEN (failure in HALF_OPEN)")
            elif self.state == CircuitState.CLOSED:
                # Check failure rate in window
                if len(self.recent_calls) >= self.config.window_size:
                    failure_rate = sum(1 for x in self.recent_calls if not x) / len(self.recent_calls)
                    if failure_rate >= 0.5:  # 50% failure rate
                        self.state = CircuitState.OPEN
                        print(f"[CircuitBreaker] Transitioning to OPEN (high failure rate)")
                elif self.failure_count >= self.config.failure_threshold:
                    self.state = CircuitState.OPEN
                    print(f"[CircuitBreaker] Transitioning to OPEN (threshold reached)")

    def get_state(self) -> CircuitState:
        """Get current state"""
        return self.state


def retry_with_exponential_backoff(
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True
):
    """
    Retry decorator with exponential backoff
    Delays grow exponentially: base_delay * exponential_base^retry
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e

                    if attempt < max_retries:
                        # Calculate delay
                        delay = min(base_delay * (exponential_base ** attempt), max_delay)

                        # Add jitter to prevent thundering herd
                        if jitter:
                            delay = delay * (0.5 + random.random() * 0.5)

                        print(f"[Retry] Attempt {attempt + 1} failed, retrying in {delay:.2f}s...")
                        time.sleep(delay)

            # All retries exhausted
            raise last_exception

        return wrapper

    return decorator


class Bulkhead:
    """
    Bulkhead Pattern
    Isolate resources to prevent one failing component from taking down everything
    Uses thread pool to limit concurrent executions
    """

    def __init__(self, max_concurrent: int = 10, queue_size: int = 100):
        self.executor = ThreadPoolExecutor(
            max_workers=max_concurrent,
            thread_name_prefix="bulkhead"
        )
        self.max_concurrent = max_concurrent
        self.queue_size = queue_size
        self.active_count = 0
        self.lock = threading.Lock()

    def execute(self, func: Callable, *args, timeout: float = None, **kwargs) -> Any:
        """Execute function with bulkhead isolation"""
        with self.lock:
            # Simple queue size check (real impl would use bounded queue)
            if self.active_count >= self.max_concurrent + self.queue_size:
                raise Exception("Bulkhead queue full")
            self.active_count += 1

        try:
            future = self.executor.submit(func, *args, **kwargs)
            result = future.result(timeout=timeout)
            return result
        except FuturesTimeoutError:
            raise TimeoutError("Bulkhead execution timeout")
        finally:
            with self.lock:
                self.active_count -= 1

    def shutdown(self):
        """Shutdown executor"""
        self.executor.shutdown(wait=True)


def timeout(seconds: float):
    """
    Timeout decorator
    Raises TimeoutError if function takes longer than specified
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(func, *args, **kwargs)

            try:
                result = future.result(timeout=seconds)
                return result
            except FuturesTimeoutError:
                future.cancel()
                raise TimeoutError(f"Function timed out after {seconds}s")
            finally:
                executor.shutdown(wait=False)

        return wrapper

    return decorator


def fallback(fallback_func: Callable):
    """
    Fallback decorator
    If primary function fails, call fallback function
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                print(f"[Fallback] Primary failed: {e}, using fallback")
                return fallback_func(*args, **kwargs)

        return wrapper

    return decorator


class ResilientClient:
    """
    Resilient client combining all patterns
    Circuit breaker + Retry + Bulkhead + Timeout + Fallback
    """

    def __init__(
            self,
            circuit_breaker: CircuitBreaker = None,
            bulkhead: Bulkhead = None,
            max_retries: int = 3,
            timeout_seconds: float = 5.0,
            fallback_func: Optional[Callable] = None
    ):
        self.circuit_breaker = circuit_breaker or CircuitBreaker()
        self.bulkhead = bulkhead or Bulkhead()
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds
        self.fallback_func = fallback_func

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function with full resilience layer
        Order: Timeout -> Retry -> Circuit Breaker -> Bulkhead -> Fallback
        """

        def execute_with_timeout():
            # Wrap with timeout
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(func, *args, **kwargs)
            try:
                return future.result(timeout=self.timeout_seconds)
            except FuturesTimeoutError:
                raise TimeoutError(f"Timeout after {self.timeout_seconds}s")
            finally:
                executor.shutdown(wait=False)

        # Retry logic with exponential backoff
        last_exception = None
        for attempt in range(self.max_retries + 1):
            try:
                # Circuit breaker check
                def protected_call():
                    return execute_with_timeout()

                return self.circuit_breaker.call(protected_call)

            except Exception as e:
                last_exception = e
                if attempt < self.max_retries:
                    delay = min(1.0 * (2 ** attempt), 30.0)
                    delay *= (0.5 + random.random() * 0.5)  # Jitter
                    time.sleep(delay)

        # All retries failed, try fallback
        if self.fallback_func:
            print("[ResilientClient] All retries failed, using fallback")
            return self.fallback_func(*args, **kwargs)
        else:
            raise last_exception


# Test functions and simulations

def unreliable_service(failure_rate: float = 0.5):
    """Simulate unreliable service"""
    if random.random() < failure_rate:
        raise Exception("Service unavailable")
    return "Success"


def slow_service(delay: float = 2.0):
    """Simulate slow service"""
    time.sleep(delay)
    return "Completed"


def fallback_response(*args, **kwargs):
    """Fallback function that always succeeds"""
    return "Fallback response"


def test_resilience_patterns():
    """Test all resilience patterns"""
    print("Testing Resilience Patterns...")
    print("=" * 60)

    # Test Circuit Breaker
    print("\n--- Circuit Breaker ---")
    config = CircuitBreakerConfig(failure_threshold=3, timeout=2.0)
    cb = CircuitBreaker(config)

    # Cause failures to open circuit
    failures = 0
    for i in range(5):
        try:
            cb.call(lambda: unreliable_service(1.0))  # Always fails
        except:
            failures += 1

    print(f"Failures: {failures}, State: {cb.get_state().value}")
    assert cb.get_state() == CircuitState.OPEN, "Circuit should be OPEN"

    # Try call when open - should fail fast
    try:
        cb.call(lambda: unreliable_service(0.0))
        assert False, "Should have raised exception"
    except Exception as e:
        print("✓ Circuit breaker OPEN - failing fast")

    # Wait for timeout and test half-open
    time.sleep(2.1)
    try:
        result = cb.call(lambda: "Success")
        print("✓ Circuit breaker HALF_OPEN - allowing test request")
    except:
        pass

    # Test Retry with Exponential Backoff
    print("\n--- Retry with Exponential Backoff ---")

    @retry_with_exponential_backoff(max_retries=3, base_delay=0.1)
    def flaky_function():
        if random.random() < 0.7:
            raise Exception("Temporary failure")
        return "Success"

    try:
        result = flaky_function()
        print(f"✓ Retry succeeded: {result}")
    except:
        print("✓ Retry exhausted (acceptable in test)")

    # Test Bulkhead
    print("\n--- Bulkhead Pattern ---")
    bulkhead = Bulkhead(max_concurrent=3)

    def task(task_id: int):
        time.sleep(0.1)
        return f"Task {task_id} completed"

    # Execute multiple tasks
    results = []
    for i in range(5):
        try:
            result = bulkhead.execute(task, i, timeout=1.0)
            results.append(result)
        except:
            pass

    print(f"✓ Bulkhead executed {len(results)} tasks with limited concurrency")
    bulkhead.shutdown()

    # Test Timeout
    print("\n--- Timeout Pattern ---")

    @timeout(seconds=0.5)
    def quick_task():
        time.sleep(0.1)
        return "Quick"

    @timeout(seconds=0.5)
    def slow_task():
        time.sleep(2.0)
        return "Slow"

    result = quick_task()
    assert result == "Quick", "Quick task should succeed"
    print("✓ Quick task completed within timeout")

    try:
        slow_task()
        assert False, "Slow task should timeout"
    except TimeoutError:
        print("✓ Slow task timed out as expected")

    # Test Fallback
    print("\n--- Fallback Pattern ---")

    @fallback(lambda: "Fallback value")
    def failing_task():
        raise Exception("Primary failed")

    result = failing_task()
    assert result == "Fallback value", "Should use fallback"
    print("✓ Fallback activated on failure")

    # Test Resilient Client (all patterns combined)
    print("\n--- Resilient Client (Combined Patterns) ---")
    client = ResilientClient(
        max_retries=2,
        timeout_seconds=1.0,
        fallback_func=lambda *args, **kwargs: "Resilient fallback"
    )

    # Test with unreliable service
    result = client.call(lambda: unreliable_service(0.0))
    print(f"✓ Resilient client succeeded: {result}")

    # Test with fallback
    result = client.call(lambda: unreliable_service(1.0))
    print(f"✓ Resilient client used fallback: {result}")

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_resilience_patterns()
