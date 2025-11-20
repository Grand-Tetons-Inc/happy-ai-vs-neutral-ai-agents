# Problem 9: Circuit Breaker and Resilience Patterns

## Problem Description
Implement comprehensive resilience layer with circuit breaker, retry with exponential backoff, bulkhead pattern, timeouts, and fallback mechanisms.

## Patterns Implemented

### 1. Circuit Breaker
- **States**: Closed (normal), Open (failing), Half-Open (testing recovery)
- **Purpose**: Prevent cascade failures, fail fast when service is down
- **Mechanism**: Opens after N failures, tests recovery after timeout

### 2. Retry with Exponential Backoff
- **Purpose**: Handle transient failures
- **Mechanism**: Retry with increasing delays
- **Features**: Configurable max retries, base delay, exponential base, jitter

### 3. Bulkhead Pattern
- **Purpose**: Resource isolation, limit concurrent executions
- **Mechanism**: Semaphore-based concurrency control
- **Benefit**: Prevents resource exhaustion

### 4. Timeout
- **Purpose**: Prevent indefinite waits
- **Mechanism**: Enforce maximum execution time
- **Benefit**: Bounds latency

### 5. Fallback
- **Purpose**: Graceful degradation
- **Mechanism**: Alternative response when primary fails
- **Benefit**: Maintains partial functionality

## Implementation Details

### Circuit Breaker States
1. **Closed**: Normal operation, requests pass through
2. **Open**: Service failing, reject requests immediately
3. **Half-Open**: Test if service recovered, allow single request

### Exponential Backoff Formula
```
delay = min(base_delay * (exponential_base ^ attempt), max_delay)
with optional jitter: delay *= (0.5 + random())
```

### Resilient Service Combination
Applies patterns in layers:
1. Bulkhead (resource isolation)
2. Circuit Breaker (fail fast)
3. Timeout (bound latency)
4. Retry (handle transient failures)
5. Fallback (graceful degradation)

## Use Cases
- Microservice communication
- External API calls
- Database connections
- Third-party service integration

## Complexity
- Circuit Breaker: O(1) per call
- Retry: O(attempts) time
- Bulkhead: O(1) acquire/release
- Combined: O(max_retries) time
