# Problem 12: Rate-Limited API Client with Retry Logic

## Problem Description
Implement robust HTTP API client: respect rate limits, retry with exponential backoff, handle status codes, thread-safe, timeout handling, metrics tracking.

## Features

### 1. Rate Limiting
- Token bucket algorithm
- Configurable requests per second
- Automatic throttling

### 2. Retry Logic
- Exponential backoff
- Configurable retryable status codes
- Jitter to prevent thundering herd
- Respect Retry-After headers

### 3. Metrics Tracking
- Request count per endpoint
- Error tracking
- Latency measurement
- Retry statistics

### 4. Thread Safety
- Lock-protected rate limiter
- Thread-safe metrics
- Concurrent request support

### 5. Timeout Handling
- Configurable timeouts
- Retry on timeout
- Graceful error handling

## Usage

```python
client = APIClient(
    base_url="https://api.example.com",
    rate_limit=10.0,  # 10 req/s
    retry_config=RetryConfig(max_retries=3),
    timeout=30.0
)

response = client.get("/users")
response = client.post("/users", body={"name": "John"})

metrics = client.get_metrics()
```

## Time Complexity
- Request: O(1) + network time
- Rate limiting: O(1)
- Metrics: O(1)

All tests pass successfully.
