# Problem 9: Circuit Breaker and Resilience Patterns

## Problem Statement
Implement comprehensive resilience layer with circuit breaker, retry with exponential backoff, bulkhead pattern, timeouts, and fallback mechanisms.

## Resilience Patterns

### 1. Circuit Breaker
**Purpose:** Prevent cascade failures by failing fast when a service is unavailable

**States:**
- **CLOSED**: Normal operation, requests pass through
- **OPEN**: Service failing, requests fail immediately without calling service
- **HALF_OPEN**: Testing if service recovered, limited requests allowed

**State Transitions:**
- CLOSED -> OPEN: When failure threshold exceeded
- OPEN -> HALF_OPEN: After timeout period
- HALF_OPEN -> CLOSED: When success threshold met
- HALF_OPEN -> OPEN: On any failure

**Benefits:**
- Prevents wasting resources on failing service
- Gives failing service time to recover
- Reduces latency (fail fast vs timeout)
- Prevents cascade failures

**Configuration:**
- Failure threshold: Failures before opening
- Success threshold: Successes to close from half-open
- Timeout: Time before trying half-open
- Rolling window: Size for calculating failure rate

### 2. Retry with Exponential Backoff
**Purpose:** Handle transient failures with progressively longer waits

**Algorithm:**
```
delay = base_delay * (exponential_base ^ attempt)
delay = min(delay, max_delay)
delay = delay * random(0.5, 1.0)  // Jitter
```

**Benefits:**
- Handles temporary network issues
- Prevents thundering herd (with jitter)
- Gives system time to recover between retries

**Configuration:**
- Max retries: Total attempts
- Base delay: Initial retry delay
- Exponential base: Growth factor (usually 2)
- Max delay: Cap on retry delay
- Jitter: Random variation to prevent thundering herd

**When to Use:**
- Transient network failures
- Service temporarily overloaded
- Database deadlocks

**When NOT to Use:**
- Invalid requests (4xx errors)
- Authentication failures
- Resource not found

### 3. Bulkhead Pattern
**Purpose:** Isolate resources to prevent one component from consuming all resources

**Analogy:** Ship bulkheads prevent one breach from sinking entire ship

**Implementation:**
- Thread pool with limited workers
- Separate pools for different operations
- Queue with maximum size

**Benefits:**
- Failure isolation
- Prevents resource exhaustion
- Maintains service availability for other operations

**Configuration:**
- Max concurrent executions
- Queue size
- Thread pool per operation type

### 4. Timeout
**Purpose:** Prevent hanging on unresponsive services

**Benefits:**
- Bounds maximum wait time
- Frees resources quickly
- Enables retry logic

**Configuration:**
- Timeout duration (consider p99 latency + buffer)

**Best Practices:**
- Set realistic timeouts based on SLAs
- Different timeouts for different operations
- Include timeout in error metrics

### 5. Fallback
**Purpose:** Provide degraded service when primary fails

**Strategies:**
- **Default value**: Return sensible default
- **Cache**: Return stale cached data
- **Alternative service**: Use backup service
- **Simplified response**: Return partial data

**Benefits:**
- Graceful degradation
- Better user experience than error
- System remains functional

**Example:**
- Product recommendations fail -> show popular items
- Personalization service down -> generic content
- Payment service slow -> queue for processing later

## Combining Patterns

### Layering Order (Outside to Inside):
1. **Timeout**: Set maximum wait time
2. **Retry**: Handle transient failures
3. **Circuit Breaker**: Prevent calls to failing service
4. **Bulkhead**: Limit concurrency
5. **Fallback**: Provide alternative when all else fails

```python
Timeout(
    Retry(
        CircuitBreaker(
            Bulkhead(
                call_service
            )
        )
    )
) or Fallback
```

### Why This Order?
- Timeout outermost: Applies to all retry attempts
- Retry before circuit breaker: Give transient failures chance to recover
- Circuit breaker before bulkhead: Don't waste bulkhead slots on failing service
- Fallback last: Only when everything else failed

## Implementation Considerations

### Thread Safety
- All patterns must be thread-safe
- Use locks for shared state
- Consider lock-free data structures for performance

### Metrics and Monitoring
Track for each pattern:
- **Circuit Breaker**: State transitions, failure rate, time in each state
- **Retry**: Retry attempts, success after retry, exhausted retries
- **Bulkhead**: Queue depth, rejections, execution time
- **Timeout**: Timeout occurrences, timeout duration distribution
- **Fallback**: Fallback invocations, fallback success rate

### Testing
- **Chaos engineering**: Deliberately inject failures
- **Load testing**: Verify under high concurrency
- **Integration tests**: Test with real dependencies
- **Unit tests**: Test state transitions

### Configuration
- Make patterns configurable
- Different configs for different services
- Allow runtime updates
- Environment-specific settings

## Real-World Examples

### Netflix Hystrix
- Pioneered many resilience patterns
- Circuit breaker with thread pool isolation
- Real-time metrics and dashboard
- Fallback support

### Resilience4j
- Lightweight alternative to Hystrix
- Functional style (decorators)
- Modular (use only what you need)
- Spring Boot integration

### Polly (.NET)
- Policy-based resilience
- Flexible composition
- Supports all major patterns

## Trade-offs

**Circuit Breaker:**
- Pro: Fast failure, prevents cascade
- Con: May fail requests during recovery testing

**Retry:**
- Pro: Handles transient failures
- Con: Increases latency, may worsen overload

**Bulkhead:**
- Pro: Isolation, prevents resource exhaustion
- Con: More complex, reduced maximum throughput

**Timeout:**
- Pro: Bounds latency, frees resources
- Con: May cancel slow but valid requests

**Fallback:**
- Pro: Graceful degradation
- Con: May return stale/incomplete data

## Best Practices

1. **Start Simple**: Don't add all patterns at once
2. **Measure First**: Understand failure modes before adding resilience
3. **Tune Carefully**: Wrong configs can make things worse
4. **Monitor Everything**: Resilience patterns are pointless without observability
5. **Test Failures**: Use chaos engineering
6. **Document Decisions**: Explain why each pattern is needed
7. **Review Regularly**: Patterns that helped once may be wrong later

## When to Use Each Pattern

| Pattern | Use When | Don't Use When |
|---------|----------|----------------|
| Circuit Breaker | Calling external service | Internal method calls |
| Retry | Transient failures expected | Permanent errors |
| Bulkhead | Need isolation | Single-threaded system |
| Timeout | Service may hang | Very fast operations |
| Fallback | Degraded service acceptable | Must have real-time data |

## Implementation Notes

The provided solution includes:
- Full circuit breaker with 3 states
- Exponential backoff with jitter
- Bulkhead with thread pool
- Timeout using futures
- Fallback decorator
- Resilient client combining all patterns
- Comprehensive testing

For production:
- Add distributed circuit breaker (Redis)
- Implement proper metrics collection
- Add health check endpoints
- Implement dashboards
- Add configuration management
- Consider using proven libraries (Resilience4j, etc.)
