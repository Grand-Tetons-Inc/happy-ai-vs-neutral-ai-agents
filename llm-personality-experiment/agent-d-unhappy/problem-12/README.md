# Problem 12: Rate-Limited API Client with Retry Logic

## Problem Statement
Implement robust HTTP API client: respect rate limits, retry with exponential backoff, handle status codes, thread-safe, timeout handling, metrics tracking.

## Key Features

### 1. Rate Limiting
- Limit requests per second
- Thread-safe sliding window implementation
- Blocks until request allowed
- Prevents API quota exhaustion

### 2. Retry Logic with Exponential Backoff
- Configurable max retries
- Exponential delay growth
- Jitter to prevent thundering herd
- Retry on specific status codes (408, 429, 500, 502, 503, 504)
- Respect Retry-After header

### 3. Thread Safety
- Safe for concurrent use from multiple threads
- Thread-safe rate limiter
- Thread-safe metrics collection
- No race conditions

### 4. Timeout Handling
- Configurable per-request timeout
- Default timeout
- Prevents hanging on slow services

### 5. Metrics Tracking
- Total requests
- Success/failure rates
- Average latency
- Retry statistics
- Status code distribution

### 6. HTTP Methods
- GET, POST, PUT, DELETE, PATCH
- Request headers
- JSON body support
- Query parameters

## Implementation Details

### Rate Limiting Algorithm
Using sliding window log approach:
1. Store timestamps of recent requests in deque
2. Remove requests older than window (1 second)
3. If under limit, allow request and add timestamp
4. If at limit, calculate wait time and sleep

**Thread Safety:**
- Lock around all rate limiter operations
- Ensures correct behavior under concurrency

### Retry Strategy
```python
delay = base_delay * (exponential_base ^ attempt)
delay = min(delay, max_delay)
if jitter:
    delay *= random(0.5, 1.0)
time.sleep(delay)
```

**Retry Conditions:**
- Status code in retry list (429, 500, 503, etc.)
- Network errors / exceptions
- Timeouts

**No Retry For:**
- 4xx client errors (except 408, 429)
- 2xx success
- Final retry attempt

### Metrics Implementation
Thread-safe counters tracking:
- Request count
- Success/failure
- Cumulative latency
- Retry count per request
- Status code histogram

### Timeout Handling
Uses request timeout parameter:
- Passed to underlying HTTP library
- Per-request override of default
- Critical for preventing hangs

## Usage Examples

### Basic Usage
```python
client = APIClient(
    base_url="https://api.example.com",
    rate_limit=10.0,  # 10 requests/second
    retry_config=RetryConfig(max_retries=3)
)

response = client.get("/users/123")
print(response.status_code, response.body)
```

### Custom Headers
```python
client = APIClient(
    base_url="https://api.example.com",
    default_headers={"Authorization": "Bearer token123"}
)

response = client.post(
    "/users",
    json_data={"name": "John"},
    headers={"X-Request-ID": "abc123"}
)
```

### Metrics
```python
# Make requests
for i in range(100):
    client.get(f"/items/{i}")

# Get metrics
metrics = client.get_metrics()
print(f"Success rate: {metrics['success_rate']:.1%}")
print(f"Avg latency: {metrics['avg_latency']:.3f}s")
print(f"Avg retries: {metrics['avg_retries']:.2f}")
```

### Concurrent Usage
```python
from concurrent.futures import ThreadPoolExecutor

def fetch_user(user_id):
    return client.get(f"/users/{user_id}")

with ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(fetch_user, i) for i in range(100)]
    responses = [f.result() for f in futures]
```

## Best Practices

### Rate Limiting
1. **Set conservative limits**: Better to be under API limits than over
2. **Monitor rate limit headers**: Many APIs return rate limit info
3. **Implement backoff on 429**: Slow down when rate limited
4. **Use token bucket for bursts**: If API allows burst traffic

### Retry Logic
1. **Don't retry client errors**: 4xx errors (except 408, 429)
2. **Exponential backoff**: Prevents overwhelming recovering service
3. **Add jitter**: Prevents thundering herd
4. **Respect Retry-After**: Server knows best when to retry
5. **Set max retries**: Prevent infinite loops
6. **Log retries**: For debugging and monitoring

### Thread Safety
1. **Use locks judiciously**: Only where needed
2. **Minimize lock duration**: Don't hold locks during I/O
3. **Test under concurrency**: Use ThreadPoolExecutor in tests
4. **Avoid deadlocks**: Consistent lock ordering

### Error Handling
1. **Distinguish error types**: Network vs. application errors
2. **Provide context**: Include URL, status, attempt number
3. **Custom exceptions**: Different exception types for different errors
4. **Fail gracefully**: Return error info, don't crash

### Metrics
1. **Track everything**: Success, failure, latency, retries
2. **Percentiles**: p50, p95, p99 latency
3. **Time windows**: Recent vs. all-time metrics
4. **Alert on anomalies**: Sudden error rate increase
5. **Export to monitoring**: Prometheus, Datadog, etc.

## Production Enhancements

### Use Proper HTTP Library
```python
import requests
import httpx  # async support

session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=0))  # Handle retries ourselves
```

### Connection Pooling
```python
from requests.adapters import HTTPAdapter

adapter = HTTPAdapter(
    pool_connections=100,
    pool_maxsize=100,
    max_retries=0
)
session.mount("https://", adapter)
```

### Circuit Breaker Integration
```python
from resilience_patterns import CircuitBreaker

client = APIClient(...)
circuit_breaker = CircuitBreaker()

response = circuit_breaker.call(
    lambda: client.get("/users/123")
)
```

### Async Support
```python
import httpx
import asyncio

async def fetch_async(url):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response

# Concurrent requests with async
tasks = [fetch_async(f"/users/{i}") for i in range(100)]
results = await asyncio.gather(*tasks)
```

### Caching
```python
from functools import lru_cache
from cachetools import TTLCache

cache = TTLCache(maxsize=1000, ttl=60)

def cached_get(url):
    if url in cache:
        return cache[url]
    response = client.get(url)
    cache[url] = response
    return response
```

### Monitoring Integration
```python
from prometheus_client import Counter, Histogram

request_counter = Counter('api_requests_total', 'Total requests')
latency_histogram = Histogram('api_latency_seconds', 'Request latency')

# In request method:
with latency_histogram.time():
    response = execute_request(...)
request_counter.inc()
```

## Testing Strategy

### Unit Tests
- Test rate limiter in isolation
- Test retry logic with mock failures
- Test metrics calculation
- Test timeout handling

### Integration Tests
- Test with real API (staging)
- Test under load
- Test concurrent requests
- Test error scenarios

### Load Tests
- Verify rate limiting under high concurrency
- Measure latency under load
- Test behavior when API is slow/failing
- Verify no memory leaks

## Common Pitfalls

1. **Not thread-safe**: Race conditions under concurrency
2. **Retry on client errors**: Wastes retries on permanent errors
3. **No jitter**: Thundering herd problem
4. **Infinite retries**: Set max retries
5. **Ignoring timeouts**: Requests hang forever
6. **Not logging retries**: Hard to debug issues
7. **Holding locks during I/O**: Poor concurrency
8. **Not respecting Retry-After**: Wastes retries

## Implementation Notes

The provided solution includes:
- Thread-safe sliding window rate limiter
- Exponential backoff with jitter
- Configurable retry logic
- Comprehensive metrics
- Thread-safe for concurrent use
- Support for custom headers and timeouts
- Mock HTTP execution for testing

For production:
- Use requests or httpx library
- Add connection pooling
- Implement proper timeout handling
- Add circuit breaker integration
- Export metrics to monitoring system
- Add request/response logging
- Implement caching where appropriate
- Add async support for higher throughput
- Handle streaming responses
- Add authentication helpers (OAuth, JWT, etc.)
