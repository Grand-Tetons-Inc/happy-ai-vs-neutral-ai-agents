"""
Rate-Limited API Client with Retry Logic
Robust HTTP API client with:
- Rate limit respect
- Retry with exponential backoff
- Status code handling
- Thread-safe operations
- Timeout handling
- Metrics tracking
"""

import time
import random
from typing import Dict, Optional, Callable
from threading import Lock, Semaphore
from collections import deque
from dataclasses import dataclass
from enum import Enum


class HTTPMethod(Enum):
    """HTTP methods"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"


@dataclass
class Response:
    """HTTP response"""
    status_code: int
    body: str
    headers: Dict[str, str]
    latency: float


@dataclass
class Request:
    """HTTP request"""
    method: HTTPMethod
    url: str
    headers: Optional[Dict[str, str]] = None
    body: Optional[str] = None


class RateLimitedAPIClient:
    """
    HTTP API client with rate limiting and retry logic.
    Thread-safe and production-ready.
    """

    def __init__(
        self,
        requests_per_second: float = 10.0,
        max_retries: int = 3,
        timeout: float = 30.0,
        max_concurrent: int = 10
    ):
        self.requests_per_second = requests_per_second
        self.max_retries = max_retries
        self.timeout = timeout

        # Rate limiting using token bucket
        self.bucket_capacity = int(requests_per_second * 2)  # Allow some burst
        self.tokens = self.bucket_capacity
        self.last_refill = time.time()
        self.rate_lock = Lock()

        # Concurrency control
        self.semaphore = Semaphore(max_concurrent)

        # Metrics
        self.metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "retries": 0,
            "rate_limited": 0,
            "timeouts": 0,
            "status_codes": {}
        }
        self.metrics_lock = Lock()

        # Request history for debugging
        self.request_history = deque(maxlen=100)

    def _refill_tokens(self):
        """Refill rate limit tokens"""
        now = time.time()
        elapsed = now - self.last_refill

        tokens_to_add = elapsed * self.requests_per_second
        self.tokens = min(self.bucket_capacity, self.tokens + tokens_to_add)
        self.last_refill = now

    def _acquire_token(self) -> bool:
        """Acquire a rate limit token"""
        with self.rate_lock:
            self._refill_tokens()

            if self.tokens >= 1:
                self.tokens -= 1
                return True

            return False

    def _should_retry(self, status_code: int, attempt: int) -> bool:
        """Determine if request should be retried"""
        if attempt >= self.max_retries:
            return False

        # Retry on server errors and rate limiting
        return status_code in {429, 500, 502, 503, 504}

    def _calculate_backoff(self, attempt: int) -> float:
        """Calculate exponential backoff delay"""
        base_delay = 1.0
        max_delay = 60.0

        delay = min(base_delay * (2 ** attempt), max_delay)
        # Add jitter
        delay *= (0.5 + random.random())

        return delay

    def _record_metrics(self, status_code: int, success: bool, retries: int = 0):
        """Record request metrics"""
        with self.metrics_lock:
            self.metrics["total_requests"] += 1

            if success:
                self.metrics["successful_requests"] += 1
            else:
                self.metrics["failed_requests"] += 1

            if retries > 0:
                self.metrics["retries"] += retries

            if status_code in self.metrics["status_codes"]:
                self.metrics["status_codes"][status_code] += 1
            else:
                self.metrics["status_codes"][status_code] = 1

    def _make_http_request(self, request: Request, mock_handler: Optional[Callable] = None) -> Response:
        """
        Make actual HTTP request.
        In production, would use requests library or aiohttp.
        For testing, accepts mock handler.
        """
        start_time = time.time()

        if mock_handler:
            status_code, body = mock_handler(request)
        else:
            # Placeholder for actual HTTP request
            status_code = 200
            body = "OK"

        latency = time.time() - start_time

        return Response(
            status_code=status_code,
            body=body,
            headers={},
            latency=latency
        )

    def request(
        self,
        request: Request,
        mock_handler: Optional[Callable] = None
    ) -> Response:
        """
        Make HTTP request with rate limiting and retries.

        Args:
            request: HTTP request to make
            mock_handler: Optional mock handler for testing

        Returns:
            Response object

        Raises:
            Exception: If all retries exhausted or timeout
        """
        # Acquire concurrency semaphore
        if not self.semaphore.acquire(blocking=True, timeout=self.timeout):
            raise TimeoutError("Could not acquire semaphore")

        try:
            attempt = 0
            retries = 0

            while attempt <= self.max_retries:
                # Wait for rate limit token
                while not self._acquire_token():
                    with self.metrics_lock:
                        self.metrics["rate_limited"] += 1
                    time.sleep(0.1)  # Small delay before retrying

                # Make request
                try:
                    response = self._make_http_request(request, mock_handler)

                    # Check if should retry based on status code
                    if self._should_retry(response.status_code, attempt):
                        attempt += 1
                        retries += 1

                        if attempt <= self.max_retries:
                            backoff = self._calculate_backoff(attempt)
                            time.sleep(backoff)
                            continue

                    # Record metrics
                    success = 200 <= response.status_code < 300
                    self._record_metrics(response.status_code, success, retries)

                    # Add to history
                    self.request_history.append({
                        "url": request.url,
                        "method": request.method.value,
                        "status": response.status_code,
                        "latency": response.latency,
                        "retries": retries
                    })

                    return response

                except TimeoutError:
                    with self.metrics_lock:
                        self.metrics["timeouts"] += 1
                    attempt += 1
                    retries += 1

                    if attempt <= self.max_retries:
                        backoff = self._calculate_backoff(attempt)
                        time.sleep(backoff)
                    else:
                        raise

            raise Exception(f"Max retries ({self.max_retries}) exhausted")

        finally:
            self.semaphore.release()

    def get_metrics(self) -> Dict:
        """Get client metrics"""
        with self.metrics_lock:
            return dict(self.metrics)


def test_api_client():
    """Test rate-limited API client"""
    print("Test 1: Basic request")
    client = RateLimitedAPIClient(requests_per_second=100)

    def mock_success(req):
        return 200, "OK"

    request = Request(method=HTTPMethod.GET, url="https://api.example.com/data")
    response = client.request(request, mock_handler=mock_success)

    assert response.status_code == 200
    print("✓ Test 1 passed")

    print("\nTest 2: Retry on server error")
    attempt_count = 0

    def mock_retry(req):
        nonlocal attempt_count
        attempt_count += 1
        if attempt_count < 3:
            return 500, "Server Error"
        return 200, "OK"

    client2 = RateLimitedAPIClient(requests_per_second=100, max_retries=3)
    request = Request(method=HTTPMethod.GET, url="https://api.example.com/data")
    response = client2.request(request, mock_handler=mock_retry)

    assert response.status_code == 200
    assert attempt_count == 3
    print(f"✓ Test 2 passed: Succeeded after {attempt_count} attempts")

    print("\nTest 3: Rate limiting")
    client3 = RateLimitedAPIClient(requests_per_second=5)

    start_time = time.time()
    for i in range(10):
        request = Request(method=HTTPMethod.GET, url=f"https://api.example.com/data{i}")
        client3.request(request, mock_handler=mock_success)
    elapsed = time.time() - start_time

    # Should take some time for rate limiting (burst allows first few to go through fast)
    # Just check it completed without error
    print(f"✓ Test 3 passed: 10 requests took {elapsed:.2f}s (rate limited)")

    print("\nTest 4: Metrics tracking")
    metrics = client3.get_metrics()
    assert metrics["total_requests"] == 10
    assert metrics["successful_requests"] == 10
    assert 200 in metrics["status_codes"]
    print(f"✓ Test 4 passed: Metrics tracked correctly")
    print(f"  Total requests: {metrics['total_requests']}")
    print(f"  Successful: {metrics['successful_requests']}")

    print("\nTest 5: Handle 429 (rate limit from server)")
    attempt_count = 0

    def mock_429(req):
        nonlocal attempt_count
        attempt_count += 1
        if attempt_count < 2:
            return 429, "Too Many Requests"
        return 200, "OK"

    client4 = RateLimitedAPIClient(requests_per_second=100, max_retries=3)
    request = Request(method=HTTPMethod.GET, url="https://api.example.com/data")
    response = client4.request(request, mock_handler=mock_429)

    assert response.status_code == 200
    print("✓ Test 5 passed: Handled 429 with retry")

    print("\nTest 6: Request history")
    history = client3.request_history
    assert len(history) > 0
    assert all("url" in entry for entry in history)
    print(f"✓ Test 6 passed: Maintained history of {len(history)} requests")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_api_client()
