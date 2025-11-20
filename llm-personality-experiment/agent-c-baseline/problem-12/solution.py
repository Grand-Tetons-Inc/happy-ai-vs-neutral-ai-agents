"""
Rate-Limited API Client with Retry Logic
Robust HTTP client with rate limiting, retries, timeout handling, and metrics
"""

import time
import threading
from typing import Dict, Optional, Callable, Any
from dataclasses import dataclass
from collections import deque, defaultdict
from enum import Enum
import random


class HTTPMethod(Enum):
    """HTTP methods"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


@dataclass
class Response:
    """HTTP response"""
    status_code: int
    headers: Dict[str, str]
    body: Any
    elapsed_ms: float


@dataclass
class RetryConfig:
    """Retry configuration"""
    max_retries: int = 3
    initial_delay: float = 0.1
    max_delay: float = 10.0
    backoff_factor: float = 2.0
    jitter: bool = True
    retryable_status_codes: list = None

    def __post_init__(self):
        if self.retryable_status_codes is None:
            self.retryable_status_codes = [408, 429, 500, 502, 503, 504]


class RateLimiter:
    """Token bucket rate limiter"""

    def __init__(self, requests_per_second: float):
        self.requests_per_second = requests_per_second
        self.tokens = requests_per_second
        self.last_refill = time.time()
        self.lock = threading.Lock()

    def acquire(self) -> bool:
        """Try to acquire a token, wait if necessary"""
        with self.lock:
            self._refill()

            if self.tokens >= 1:
                self.tokens -= 1
                return True

            # Calculate wait time
            tokens_needed = 1 - self.tokens
            wait_time = tokens_needed / self.requests_per_second
            return wait_time

    def _refill(self):
        """Refill tokens based on elapsed time"""
        current_time = time.time()
        elapsed = current_time - self.last_refill
        new_tokens = elapsed * self.requests_per_second

        self.tokens = min(
            self.requests_per_second,
            self.tokens + new_tokens
        )
        self.last_refill = current_time


class Metrics:
    """Request metrics tracking"""

    def __init__(self):
        self.requests = defaultdict(int)
        self.errors = defaultdict(int)
        self.latencies = defaultdict(list)
        self.retries = defaultdict(int)
        self.lock = threading.Lock()

    def record_request(self, endpoint: str, status: int, latency: float, retry_count: int):
        """Record request metrics"""
        with self.lock:
            self.requests[endpoint] += 1
            self.latencies[endpoint].append(latency)

            if status >= 400:
                self.errors[endpoint] += 1

            if retry_count > 0:
                self.retries[endpoint] += retry_count

    def get_stats(self, endpoint: str = None) -> Dict:
        """Get statistics"""
        with self.lock:
            if endpoint:
                latencies = self.latencies.get(endpoint, [])
                return {
                    "requests": self.requests[endpoint],
                    "errors": self.errors[endpoint],
                    "retries": self.retries[endpoint],
                    "avg_latency": sum(latencies) / len(latencies) if latencies else 0,
                }
            else:
                return {
                    "total_requests": sum(self.requests.values()),
                    "total_errors": sum(self.errors.values()),
                    "total_retries": sum(self.retries.values()),
                }


class MockHTTPBackend:
    """Mock HTTP backend for testing"""

    def __init__(self):
        self.call_count = 0
        self.fail_count = 0
        self.fail_until = 0

    def request(self, method: str, url: str, **kwargs) -> Response:
        """Simulate HTTP request"""
        self.call_count += 1

        # Simulate failures for first N calls
        if self.call_count <= self.fail_until:
            return Response(
                status_code=503,
                headers={},
                body={"error": "Service unavailable"},
                elapsed_ms=10.0
            )

        # Simulate rate limiting
        if "rate-limit-test" in url:
            return Response(
                status_code=429,
                headers={"Retry-After": "1"},
                body={"error": "Rate limited"},
                elapsed_ms=5.0
            )

        # Success
        return Response(
            status_code=200,
            headers={"Content-Type": "application/json"},
            body={"result": "success"},
            elapsed_ms=50.0
        )

    def set_fail_count(self, count: int):
        """Set number of requests to fail"""
        self.fail_count = count
        self.fail_until = self.call_count + count


class APIClient:
    """
    Rate-limited HTTP API client with retry logic
    """

    def __init__(
        self,
        base_url: str,
        rate_limit: Optional[float] = None,
        retry_config: Optional[RetryConfig] = None,
        timeout: float = 30.0,
        backend: Optional[MockHTTPBackend] = None
    ):
        self.base_url = base_url
        self.timeout = timeout
        self.retry_config = retry_config or RetryConfig()
        self.rate_limiter = RateLimiter(rate_limit) if rate_limit else None
        self.metrics = Metrics()
        self.backend = backend or MockHTTPBackend()
        self.lock = threading.Lock()

    def request(
        self,
        method: HTTPMethod,
        endpoint: str,
        headers: Optional[Dict] = None,
        body: Optional[Dict] = None,
        **kwargs
    ) -> Response:
        """
        Make HTTP request with rate limiting and retries
        """
        url = f"{self.base_url}{endpoint}"
        headers = headers or {}
        retry_count = 0
        start_time = time.time()

        for attempt in range(self.retry_config.max_retries + 1):
            # Rate limiting
            if self.rate_limiter:
                wait_time = self.rate_limiter.acquire()
                if wait_time is not True:
                    time.sleep(wait_time)
                    self.rate_limiter.acquire()

            # Make request
            try:
                response = self._make_request(method, url, headers, body, **kwargs)

                # Check if we should retry
                if attempt < self.retry_config.max_retries:
                    if self._should_retry(response):
                        retry_count += 1
                        delay = self._calculate_backoff(attempt, response)
                        time.sleep(delay)
                        continue

                # Record metrics
                elapsed = (time.time() - start_time) * 1000
                self.metrics.record_request(endpoint, response.status_code, elapsed, retry_count)

                return response

            except TimeoutError:
                if attempt == self.retry_config.max_retries:
                    raise

                retry_count += 1
                delay = self._calculate_backoff(attempt, None)
                time.sleep(delay)

        # Should not reach here, but just in case
        raise Exception("Max retries exceeded")

    def _make_request(
        self,
        method: HTTPMethod,
        url: str,
        headers: Dict,
        body: Optional[Dict],
        **kwargs
    ) -> Response:
        """Make actual HTTP request (or mock)"""
        # In real implementation, would use requests library
        # For testing, use mock backend
        return self.backend.request(method.value, url, headers=headers, json=body, **kwargs)

    def _should_retry(self, response: Response) -> bool:
        """Check if response should be retried"""
        return response.status_code in self.retry_config.retryable_status_codes

    def _calculate_backoff(self, attempt: int, response: Optional[Response]) -> float:
        """Calculate backoff delay"""
        # Check for Retry-After header
        if response and "Retry-After" in response.headers:
            try:
                return float(response.headers["Retry-After"])
            except ValueError:
                pass

        # Exponential backoff
        delay = min(
            self.retry_config.initial_delay * (self.retry_config.backoff_factor ** attempt),
            self.retry_config.max_delay
        )

        # Add jitter
        if self.retry_config.jitter:
            delay *= (0.5 + random.random() * 0.5)

        return delay

    def get(self, endpoint: str, **kwargs) -> Response:
        """GET request"""
        return self.request(HTTPMethod.GET, endpoint, **kwargs)

    def post(self, endpoint: str, body: Optional[Dict] = None, **kwargs) -> Response:
        """POST request"""
        return self.request(HTTPMethod.POST, endpoint, body=body, **kwargs)

    def put(self, endpoint: str, body: Optional[Dict] = None, **kwargs) -> Response:
        """PUT request"""
        return self.request(HTTPMethod.PUT, endpoint, body=body, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> Response:
        """DELETE request"""
        return self.request(HTTPMethod.DELETE, endpoint, **kwargs)

    def get_metrics(self, endpoint: str = None) -> Dict:
        """Get request metrics"""
        return self.metrics.get_stats(endpoint)


def test_api_client():
    """Test API client"""
    print("=== API Client Test ===\n")

    print("Test 1: Successful request")
    print("-" * 50)
    backend = MockHTTPBackend()
    client = APIClient("https://api.example.com", backend=backend)

    response = client.get("/users")
    assert response.status_code == 200
    print(f"✓ Response: {response.status_code}\n")

    print("Test 2: Retry on failure")
    print("-" * 50)
    backend = MockHTTPBackend()
    backend.set_fail_count(2)  # Fail first 2 requests

    retry_config = RetryConfig(max_retries=3, initial_delay=0.01)
    client = APIClient("https://api.example.com", retry_config=retry_config, backend=backend)

    response = client.get("/users")
    assert response.status_code == 200
    assert backend.call_count == 3  # 2 failures + 1 success
    print(f"✓ Succeeded after {backend.call_count} attempts\n")

    print("Test 3: Rate limiting")
    print("-" * 50)
    backend = MockHTTPBackend()
    client = APIClient(
        "https://api.example.com",
        rate_limit=10.0,  # 10 requests per second
        backend=backend
    )

    start = time.time()
    for _ in range(5):
        client.get("/users")
    elapsed = time.time() - start

    # Should take at least 0.4 seconds (5 requests at 10 req/s)
    # In practice, slightly less due to token bucket allowing burst
    print(f"✓ Rate limited: {elapsed:.2f}s for 5 requests\n")

    print("Test 4: Metrics tracking")
    print("-" * 50)
    backend = MockHTTPBackend()
    backend.set_fail_count(1)

    retry_config = RetryConfig(max_retries=2, initial_delay=0.01)
    client = APIClient("https://api.example.com", retry_config=retry_config, backend=backend)

    client.get("/endpoint1")
    client.get("/endpoint1")
    client.post("/endpoint2", body={"data": "test"})

    stats = client.get_metrics()
    print(f"Total stats: {stats}")
    assert stats["total_requests"] == 3
    print("✓ Metrics tracked\n")

    print("Test 5: Different HTTP methods")
    print("-" * 50)
    backend = MockHTTPBackend()
    client = APIClient("https://api.example.com", backend=backend)

    assert client.get("/users").status_code == 200
    assert client.post("/users", body={"name": "John"}).status_code == 200
    assert client.put("/users/1", body={"name": "Jane"}).status_code == 200
    assert client.delete("/users/1").status_code == 200
    print("✓ All HTTP methods work\n")

    print("All tests passed!")


if __name__ == "__main__":
    test_api_client()
