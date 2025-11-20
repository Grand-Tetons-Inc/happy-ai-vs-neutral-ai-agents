# Problem 12: Rate-Limited API Client with Retry Logic

## Problem Description
Implement robust HTTP API client: respect rate limits, retry with exponential backoff, handle status codes, thread-safe, timeout handling, metrics tracking.

## Features

### 1. Rate Limiting (Token Bucket)
- Configurable requests per second
- Burst capacity for flexibility
- Token refill at constant rate
- Thread-safe token acquisition

### 2. Retry with Exponential Backoff
- Retries on server errors (500, 502, 503, 504)
- Retries on rate limit errors (429)
- Exponential backoff with jitter
- Configurable max retries

### 3. Concurrency Control
- Semaphore-based concurrency limiting
- Prevents resource exhaustion
- Timeout on semaphore acquisition

### 4. Metrics Tracking
- Total/successful/failed requests
- Retry counts
- Status code distribution
- Rate limiting events
- Request history

### 5. Thread Safety
- All operations are thread-safe
- Multiple locks for different concerns
- Safe concurrent access

## Implementation Details

### Token Bucket Algorithm
```
tokens = min(capacity, tokens + elapsed * rate)
if tokens >= 1:
    tokens -= 1
    allow_request()
```

### Retry Logic
- Retry on: 429, 500, 502, 503, 504
- Backoff: min(base * 2^attempt, max)
- Jitter: delay * (0.5 + random())

### Concurrency Model
- Semaphore limits concurrent requests
- Rate limiter controls request rate
- Both work together for control

## Complexity
- Rate limit check: O(1)
- Request with retries: O(max_retries)
- Metrics recording: O(1)

## Production Considerations
- Use async I/O for better performance
- Implement connection pooling
- Add circuit breakers
- Monitor metrics for tuning
- Implement request queueing
- Add authentication handling
