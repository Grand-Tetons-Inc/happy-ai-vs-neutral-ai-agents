# Problem 8: Distributed Rate Limiter

## Problem Description
Design a distributed rate limiting system supporting multiple strategies (fixed window, sliding window, token bucket) handling millions of requests per second.

## Rate Limiting Strategies

### 1. Fixed Window
- Count requests in fixed time windows
- Simple and memory efficient
- Drawback: Burst at window boundaries

### 2. Sliding Window Log
- Track individual request timestamps
- Most accurate
- Higher memory overhead

### 3. Sliding Window Counter
- Weighted average of current and previous windows
- Balances accuracy and efficiency
- Good compromise solution

### 4. Token Bucket
- Allows controlled bursts
- Tokens refill at constant rate
- Smooth traffic shaping

### 5. Leaky Bucket
- Queue with constant leak rate
- Smooths out bursts
- Fixed processing rate

## Implementation Details

### Thread Safety
- Locks protect shared state
- Each limiter maintains its own state

### Distributed Architecture
- Consistent hashing for key-to-shard mapping
- Each shard runs independent limiter
- Horizontal scaling capability

## Complexity

### Fixed Window:
- Time: O(1) per request
- Space: O(users)

### Sliding Window Log:
- Time: O(log N) for cleanup, O(1) for check
- Space: O(users × requests_per_window)

### Token Bucket:
- Time: O(1)
- Space: O(users)

## Production Considerations
- Use Redis for distributed state
- Lua scripts for atomic operations
- Monitor hit rates and adjust limits
- Different limits per API endpoint/user tier
- Graceful degradation when rate limited
