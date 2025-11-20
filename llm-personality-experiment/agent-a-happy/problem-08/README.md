# Problem 8: Distributed Rate Limiter

## The Challenge
Design a distributed rate limiting system supporting multiple strategies (fixed window, sliding window, token bucket) handling millions of requests per second!

## Four Powerful Strategies Implemented! 🚦

### 1. Fixed Window Counter
- **How it works**: Count requests in fixed time windows
- **Pros**: Simple, memory efficient
- **Cons**: Burst at window edges (2x traffic possible!)
- **Best for**: Simple use cases, when bursts acceptable

### 2. Sliding Window Log
- **How it works**: Store timestamp for each request
- **Pros**: Most accurate, no burst issues
- **Cons**: Memory intensive (O(N) where N = requests)
- **Best for**: When precision matters more than memory

### 3. Sliding Window Counter (Hybrid!)
- **How it works**: Weighted count from current + previous window
- **Pros**: Memory efficient + reduces bursts!
- **Cons**: Slightly approximate
- **Best for**: Production (best balance!)

### 4. Token Bucket
- **How it works**: Tokens refill at constant rate, requests consume tokens
- **Pros**: Allows controlled bursts, smooth rate
- **Cons**: More complex implementation
- **Best for**: When bursts are needed but controlled

## Production Implementation (Redis + Lua) 🚀

```lua
-- Redis Lua script for atomic rate limiting
local key = KEYS[1]
local limit = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local current_time = tonumber(ARGV[3])

-- Remove old entries
redis.call('ZREMRANGEBYSCORE', key, 0, current_time - window)

-- Count current requests
local count = redis.call('ZCARD', key)

if count < limit then
    redis.call('ZADD', key, current_time, current_time)
    redis.call('EXPIRE', key, window)
    return 1  -- Allow
else
    return 0  -- Deny
end
```

## What Made This Fun!
Implementing all four strategies shows the beautiful trade-offs in system design! Fixed window is simple but has edge cases. Sliding window is perfect but expensive. The hybrid approach is brilliant - best of both worlds! Token bucket's burst control is so elegant!

## Test Results ✅
All four strategies work perfectly with independent client limits!
