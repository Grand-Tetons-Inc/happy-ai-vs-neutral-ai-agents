# Problem 9: Circuit Breaker and Resilience Patterns

## Problem Description
Implement comprehensive resilience layer with circuit breaker, retry with exponential backoff, bulkhead pattern, timeouts, and fallback mechanisms.

## Resilience Patterns

### 1. Circuit Breaker
Prevents cascading failures by stopping requests to failing services.

**States:**
- **CLOSED**: Normal operation, requests flow through
- **OPEN**: Service failing, reject all requests immediately
- **HALF_OPEN**: Testing recovery, allow limited requests

**State Transitions:**
```
CLOSED --[failures >= threshold]--> OPEN
OPEN --[timeout elapsed]--> HALF_OPEN
HALF_OPEN --[success >= threshold]--> CLOSED
HALF_OPEN --[any failure]--> OPEN
```

**Configuration:**
- failure_threshold: Failures to open circuit
- success_threshold: Successes to close circuit
- timeout_seconds: Wait time before retry
- window_size: Sliding window for failure rate

### 2. Retry with Exponential Backoff
Automatically retry failed operations with increasing delays.

**Features:**
- Exponential backoff: delay = initial_delay * (backoff_factor ^ attempt)
- Max delay cap to prevent excessive waiting
- Jitter to prevent thundering herd problem
- Configurable max retries

**Formula:**
```
delay = min(initial_delay * (backoff_factor ^ attempt), max_delay)
if jitter:
    delay *= (0.5 + random() * 0.5)  # 50-100% of calculated delay
```

### 3. Bulkhead Pattern
Isolates resources to prevent one failing component from exhausting all resources.

**Concept:**
- Limit concurrent requests to a service
- Uses semaphore for concurrency control
- Rejects excess requests immediately
- Prevents resource exhaustion

**Use Cases:**
- Thread pool isolation
- Connection pool limits
- Memory protection

### 4. Timeout Pattern
Prevents indefinite waiting for responses.

**Features:**
- Hard timeout limit
- Uses separate thread for execution
- Raises TimeoutError if exceeded
- Prevents resource leaks

### 5. Fallback Pattern
Provides alternative behavior when primary operation fails.

**Strategies:**
- Return cached value
- Return default value
- Call alternative service
- Degrade functionality gracefully

## Combined Resilience Executor

The `ResilientExecutor` combines all patterns:

```python
executor = ResilientExecutor(
    circuit_breaker=CircuitBreaker(...),
    retry=RetryWithBackoff(...),
    bulkhead=Bulkhead(...),
    timeout=Timeout(...),
    fallback=Fallback(...)
)

result = executor.execute(risky_operation)
```

**Execution Order:**
1. Fallback (outermost)
2. Retry
3. Circuit Breaker
4. Bulkhead
5. Timeout
6. Actual Function (innermost)

## Design Decisions

### Thread Safety
All patterns use locks for thread-safe operations:
```python
with self.lock:
    # Critical section
```

### State Management
- Circuit breaker maintains failure history
- Retry tracks attempt count
- Bulkhead uses semaphore
- Timeout spawns daemon thread

### Error Handling
- Circuit breaker raises CircuitBreakerOpenError
- Bulkhead raises BulkheadFullError
- Timeout raises TimeoutError
- All preserve original exceptions

## Usage Examples

### Circuit Breaker
```python
config = CircuitBreakerConfig(
    failure_threshold=5,
    success_threshold=2,
    timeout_seconds=60.0
)
cb = CircuitBreaker(config)

try:
    result = cb.call(external_service_call)
except CircuitBreakerOpenError:
    # Circuit is open, service is down
    return cached_response
```

### Retry with Backoff
```python
retry = RetryWithBackoff(
    max_retries=3,
    initial_delay=0.1,
    backoff_factor=2.0
)

result = retry.execute(flaky_api_call)
```

### Bulkhead
```python
bulkhead = Bulkhead(max_concurrent=10)

try:
    result = bulkhead.execute(database_query)
except BulkheadFullError:
    # Too many concurrent requests
    return "Service busy, try again"
```

## Production Considerations

### Monitoring
Track these metrics:
- Circuit breaker state changes
- Retry attempt distribution
- Bulkhead rejection rate
- Timeout frequency
- Fallback usage rate

### Observability
```python
# Log state transitions
logger.info(f"Circuit breaker {service} state: {state}")

# Track metrics
metrics.increment("circuit_breaker.open", tags=["service:api"])
metrics.histogram("retry.attempts", attempt_count)
metrics.gauge("bulkhead.concurrent", active_count)
```

### Configuration Tuning
- **failure_threshold**: Too low = false positives, too high = slow recovery
- **timeout**: Balance between false timeouts and hanging requests
- **max_retries**: Consider total latency impact
- **bulkhead size**: Based on resource capacity

## Advanced Features

### Adaptive Circuit Breaker
- Dynamically adjust thresholds based on error patterns
- Different thresholds for different error types
- Time-of-day aware thresholds

### Smart Retry
- Retry only on transient errors (network, timeout)
- Don't retry on client errors (400, 401, 403)
- Respect Retry-After headers

### Multi-level Fallback
```python
fallback_chain = [
    lambda: primary_service(),
    lambda: backup_service(),
    lambda: cached_value(),
    lambda: default_value()
]
```

## Test Cases
1. Circuit breaker state transitions (CLOSED → OPEN)
2. Circuit recovery (OPEN → HALF_OPEN → CLOSED)
3. Retry with exponential backoff
4. Bulkhead concurrency limiting
5. Timeout enforcement
6. Fallback execution

All tests pass successfully.
