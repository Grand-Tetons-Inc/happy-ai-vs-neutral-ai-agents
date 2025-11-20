# Problem 8: Distributed Rate Limiter

## Problem Statement
Design a distributed rate limiting system supporting multiple strategies (fixed window, sliding window, token bucket) handling millions of requests per second.

## Rate Limiting Algorithms

### 1. Fixed Window Counter
**Algorithm:**
- Divide time into fixed windows
- Count requests in current window
- Reset counter at window boundary

**Pros:**
- Simple to implement
- Memory efficient
- Fast O(1) operations

**Cons:**
- Burst problem at window boundaries
- Can allow 2x rate at boundary (requests at end of one window + start of next)

**Use Case:** Simple rate limiting where boundary bursts are acceptable

### 2. Sliding Window Log
**Algorithm:**
- Store timestamp of each request
- Remove timestamps outside window
- Count remaining timestamps

**Pros:**
- Very accurate
- No burst problem
- Handles any window size

**Cons:**
- Memory intensive (stores all timestamps)
- O(n) cleanup operation
- Not ideal for high traffic

**Use Case:** When accuracy is critical and traffic is moderate

### 3. Sliding Window Counter
**Algorithm:**
- Hybrid of fixed window and sliding window
- Use weighted count from previous window
- Formula: `prev_count * (1 - elapsed_ratio) + curr_count`

**Pros:**
- Memory efficient (only 2 counters)
- Good approximation of true sliding window
- O(1) operations

**Cons:**
- Not perfectly accurate
- Approximation may allow slightly over limit

**Use Case:** High traffic scenarios needing memory efficiency with good accuracy

### 4. Token Bucket
**Algorithm:**
- Bucket holds tokens (capacity = max_requests)
- Tokens refill at constant rate
- Each request consumes 1 token
- Allow if tokens available

**Pros:**
- Allows controlled bursts
- Smooth rate limiting
- Flexible (separate capacity and refill rate)

**Cons:**
- More complex implementation
- Requires floating point arithmetic

**Use Case:** APIs where bursts are acceptable but average rate matters

### 5. Leaky Bucket
**Algorithm:**
- Requests enter queue
- Process requests at constant rate (leak rate)
- Reject if queue full

**Pros:**
- Very smooth output rate
- No bursts in output
- Queue-based approach intuitive

**Cons:**
- Adds latency (queuing)
- Memory for queue
- Complex to tune

**Use Case:** When consistent output rate is critical

## Distributed Implementation

### Challenges
1. **State Synchronization**: Multiple servers need shared state
2. **Race Conditions**: Concurrent updates to counters
3. **Atomic Operations**: Check-and-increment must be atomic
4. **Clock Skew**: Different server times
5. **Network Partitions**: Temporary disconnections

### Solutions

#### Redis-Based Implementation

**Fixed Window:**
```python
# Pseudo-code for Redis
key = f"ratelimit:{user_id}:{current_window}"
count = INCR(key)
if count == 1:
    EXPIRE(key, window_size)
return count <= max_requests
```

**Sliding Window (ZSET):**
```python
# Pseudo-code for Redis
key = f"ratelimit:{user_id}"
now = time.time()
window_start = now - window_size

# Remove old entries
ZREMRANGEBYSCORE(key, 0, window_start)

# Count entries in window
count = ZCARD(key)

if count < max_requests:
    ZADD(key, now, f"{now}:{unique_id}")
    EXPIRE(key, window_size)
    return True
return False
```

**Token Bucket (Lua Script):**
```lua
-- Atomic token bucket using Redis Lua script
local tokens_key = KEYS[1]
local timestamp_key = KEYS[2]
local rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local last_refill = tonumber(redis.call("get", timestamp_key) or now)
local tokens = tonumber(redis.call("get", tokens_key) or capacity)

-- Refill tokens
local elapsed = now - last_refill
local new_tokens = math.min(capacity, tokens + elapsed * rate)

if new_tokens >= 1 then
    redis.call("set", tokens_key, new_tokens - 1)
    redis.call("set", timestamp_key, now)
    return 1
else
    return 0
end
```

### Distributed System Considerations

#### Consistency Trade-offs
- **Strong Consistency**: Slower, uses locks/transactions
- **Eventual Consistency**: Faster, may briefly exceed limit
- **Practical Approach**: Eventual consistency is usually acceptable for rate limiting

#### Partitioning Strategies
1. **By User ID**: Hash user ID to determine Redis instance
2. **By Endpoint**: Separate limits per API endpoint
3. **Geographic**: Regional rate limiters for lower latency

#### High Availability
- **Redis Cluster**: Automatic sharding and failover
- **Sentinel**: Monitor and failover for Redis
- **Multi-Region**: Rate limiters in multiple regions
- **Graceful Degradation**: Allow requests if Redis unavailable

## Performance Optimization

### Local Cache + Distributed State
1. Local in-memory cache for hot paths
2. Sync with distributed state periodically
3. Trade accuracy for performance
4. Example: Cache allows 90% of limit locally, check distributed for remaining 10%

### Batching
- Batch increment operations
- Reduce Redis round trips
- Trade real-time accuracy for throughput

### Bloom Filters
- Quick check if user likely over limit
- Reduce unnecessary Redis calls
- False positives acceptable (just check Redis)

## Monitoring

### Metrics to Track
- Rate limit hits (blocked requests)
- Rate limit utilization (% of limit used)
- Latency of rate limit checks
- Redis operation latency
- Error rates

### Alerts
- High rate limit hit rate (possible attack)
- Redis unavailable
- Increased latency
- Memory pressure

## Implementation Notes

The provided solution includes:
- All 5 rate limiting algorithms
- Thread-safe implementations
- Simulated distributed (Redis-like) implementation
- Multi-user isolation
- Comprehensive testing

For production:
- Use actual Redis cluster
- Implement Lua scripts for atomic operations
- Add distributed tracing
- Implement circuit breaker for Redis failures
- Add comprehensive metrics
- Consider geo-distribution
- Implement admin API for limit overrides
- Add allowlist/blocklist support

## Algorithm Comparison

| Algorithm | Memory | Accuracy | Bursts | Complexity |
|-----------|--------|----------|---------|------------|
| Fixed Window | O(1) | Low | Yes (2x at boundary) | Simple |
| Sliding Log | O(n) | Perfect | No | Medium |
| Sliding Counter | O(1) | Good | Minimal | Medium |
| Token Bucket | O(1) | Good | Controlled | Medium |
| Leaky Bucket | O(n) | Perfect | None | Complex |

## Choosing the Right Algorithm

- **Fixed Window**: Simple apps, low traffic
- **Sliding Window Log**: Critical accuracy, moderate traffic
- **Sliding Window Counter**: High traffic, need efficiency and accuracy
- **Token Bucket**: APIs with burst tolerance, cloud services
- **Leaky Bucket**: Streaming, consistent output rate critical
