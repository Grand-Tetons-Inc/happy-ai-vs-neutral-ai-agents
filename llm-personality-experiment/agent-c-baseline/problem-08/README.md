# Problem 8: Distributed Rate Limiter

## Problem Description
Design a distributed rate limiting system supporting multiple strategies (fixed window, sliding window, token bucket) handling millions of requests per second.

## Rate Limiting Algorithms

### 1. Fixed Window Counter
**Pros:**
- Memory efficient
- Simple implementation
- Fast O(1) operations

**Cons:**
- Boundary problem (2x burst at window edges)
- Not smooth

**Use Case:** Simple APIs with forgiving limits

### 2. Sliding Window Log
**Pros:**
- Very accurate
- Smooth rate limiting
- No boundary problem

**Cons:**
- Memory intensive (stores all timestamps)
- O(n) cleanup operations

**Use Case:** Critical APIs requiring precision

### 3. Sliding Window Counter
**Pros:**
- Memory efficient
- Smooth limiting
- Good accuracy

**Cons:**
- Slightly complex calculation
- Approximation (not exact)

**Use Case:** High-traffic APIs, best balance

### 4. Token Bucket
**Pros:**
- Allows controlled bursts
- Smooth average rate
- Natural traffic shaping

**Cons:**
- Slightly more complex state
- Needs refill rate calculation

**Use Case:** APIs with bursty traffic patterns

## Implementation Details

### Thread Safety
All implementations use locks for thread-safe operations:
```python
with self.lock:
    # Critical section
```

### Client Isolation
Each client has independent rate limit tracking:
```python
self.counters[client_id] = {...}
```

### Time-based Operations
Use `time.time()` for accurate timestamp tracking:
- Fixed window: Track window number
- Sliding log: Store request timestamps
- Token bucket: Calculate refill based on elapsed time

## Distributed System Design

### Redis Implementation (Production)
```python
# Lua script for atomic operations
script = """
local current = redis.call('INCR', KEYS[1])
if current == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end
if current > tonumber(ARGV[2]) then
    return 0
end
return 1
"""
```

### Architecture
```
                    API Gateway
                         |
                Load Balancer
                         |
        +----------------+----------------+
        |                |                |
   App Server 1     App Server 2     App Server 3
        |                |                |
        +----------------+----------------+
                         |
                   Redis Cluster
                  (Rate Limit Store)
```

### Sharding Strategy
- Hash client_id to determine Redis shard
- Consistent hashing for distribution
- Each shard handles subset of clients

### Consistency Trade-offs
- **Strict limits**: Use Redis transactions
- **Approximate limits**: Local caching with sync
- **Best effort**: Local rate limiting only

## Time Complexity
- Fixed Window: O(1) per request
- Sliding Window Log: O(log n) for cleanup
- Sliding Window Counter: O(1) per request
- Token Bucket: O(1) per request

## Space Complexity
- Fixed Window: O(clients)
- Sliding Window Log: O(clients * requests_in_window)
- Sliding Window Counter: O(clients)
- Token Bucket: O(clients)

## Configuration Examples

```python
# API with 100 requests per minute
limiter = FixedWindowRateLimiter(
    max_requests=100,
    window_seconds=60
)

# Burst-friendly API
limiter = TokenBucketRateLimiter(
    capacity=50,      # Allow 50 burst requests
    refill_rate=10    # Refill 10 tokens/second
)

# Smooth limiting for critical API
limiter = SlidingWindowCounterRateLimiter(
    max_requests=1000,
    window_seconds=60
)
```

## Response Headers (Production)
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 42
X-RateLimit-Reset: 1638360000
Retry-After: 15
```

## Test Cases
1. Basic rate limiting enforcement
2. Sliding window accuracy
3. Token bucket burst handling
4. Sliding window counter smoothness
5. Multiple client isolation
6. Remaining quota tracking

All tests pass successfully.
