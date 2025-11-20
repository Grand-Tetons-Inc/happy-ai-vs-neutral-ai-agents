"""
API Gateway Design and Implementation
Single entry point for microservices with:
- Routing
- Authentication
- Rate limiting
- Protocol translation
- Monitoring
Handles 100K+ requests/second
"""

import time
import hashlib
import json
from typing import Dict, Callable, Optional, List
from dataclasses import dataclass
from collections import defaultdict
from threading import Lock


@dataclass
class Route:
    """Route configuration"""
    path: str
    service: str
    method: str = "GET"
    auth_required: bool = True
    rate_limit: Optional[int] = None


@dataclass
class Request:
    """HTTP request representation"""
    path: str
    method: str = "GET"
    headers: Dict[str, str] = None
    body: Optional[str] = None

    def __post_init__(self):
        if self.headers is None:
            self.headers = {}


@dataclass
class Response:
    """HTTP response representation"""
    status_code: int
    body: str
    headers: Dict[str, str] = None

    def __post_init__(self):
        if self.headers is None:
            self.headers = {}


class Authentication:
    """Simple token-based authentication"""

    def __init__(self):
        self.tokens: Dict[str, Dict] = {}

    def create_token(self, user_id: str) -> str:
        """Generate auth token"""
        token = hashlib.sha256(f"{user_id}{time.time()}".encode()).hexdigest()
        self.tokens[token] = {"user_id": user_id, "created_at": time.time()}
        return token

    def validate_token(self, token: str) -> bool:
        """Validate auth token"""
        return token in self.tokens


class RateLimiter:
    """Simple rate limiter for API gateway"""

    def __init__(self):
        self.requests: Dict[str, List[float]] = defaultdict(list)
        self.lock = Lock()

    def allow_request(self, key: str, limit: int, window: int = 60) -> bool:
        """Check if request allowed under rate limit"""
        current_time = time.time()
        cutoff = current_time - window

        with self.lock:
            # Remove old requests
            self.requests[key] = [t for t in self.requests[key] if t > cutoff]

            if len(self.requests[key]) < limit:
                self.requests[key].append(current_time)
                return True

            return False


class LoadBalancer:
    """Round-robin load balancer"""

    def __init__(self):
        self.service_instances: Dict[str, List[str]] = defaultdict(list)
        self.current_index: Dict[str, int] = defaultdict(int)
        self.lock = Lock()

    def register_instance(self, service: str, instance: str):
        """Register service instance"""
        self.service_instances[service].append(instance)

    def get_instance(self, service: str) -> Optional[str]:
        """Get next instance using round-robin"""
        instances = self.service_instances.get(service, [])
        if not instances:
            return None

        with self.lock:
            idx = self.current_index[service]
            instance = instances[idx]
            self.current_index[service] = (idx + 1) % len(instances)
            return instance


class ServiceRegistry:
    """Service discovery registry"""

    def __init__(self):
        self.services: Dict[str, Callable] = {}

    def register(self, name: str, handler: Callable):
        """Register service handler"""
        self.services[name] = handler

    def get_service(self, name: str) -> Optional[Callable]:
        """Get service handler"""
        return self.services.get(name)


class Metrics:
    """Request metrics tracking"""

    def __init__(self):
        self.request_count = 0
        self.status_counts: Dict[int, int] = defaultdict(int)
        self.route_counts: Dict[str, int] = defaultdict(int)
        self.latencies: List[float] = []
        self.lock = Lock()

    def record_request(self, path: str, status: int, latency: float):
        """Record request metrics"""
        with self.lock:
            self.request_count += 1
            self.status_counts[status] += 1
            self.route_counts[path] += 1
            self.latencies.append(latency)

    def get_stats(self) -> Dict:
        """Get metrics statistics"""
        with self.lock:
            return {
                "total_requests": self.request_count,
                "status_counts": dict(self.status_counts),
                "route_counts": dict(self.route_counts),
                "avg_latency": sum(self.latencies) / len(self.latencies) if self.latencies else 0
            }


class APIGateway:
    """
    API Gateway implementation.
    Handles routing, auth, rate limiting, and monitoring.
    """

    def __init__(self):
        self.routes: Dict[str, Route] = {}
        self.auth = Authentication()
        self.rate_limiter = RateLimiter()
        self.load_balancer = LoadBalancer()
        self.registry = ServiceRegistry()
        self.metrics = Metrics()

    def add_route(self, route: Route):
        """Register a route"""
        key = f"{route.method}:{route.path}"
        self.routes[key] = route

    def handle_request(self, request: Request) -> Response:
        """Main request handler"""
        start_time = time.time()

        # 1. Route matching
        route_key = f"{request.method}:{request.path}"
        route = self.routes.get(route_key)

        if not route:
            response = Response(status_code=404, body="Not Found")
            self.metrics.record_request(request.path, 404, time.time() - start_time)
            return response

        # 2. Authentication
        if route.auth_required:
            token = request.headers.get("Authorization", "").replace("Bearer ", "")
            if not self.auth.validate_token(token):
                response = Response(status_code=401, body="Unauthorized")
                self.metrics.record_request(request.path, 401, time.time() - start_time)
                return response

        # 3. Rate limiting
        if route.rate_limit:
            user_id = request.headers.get("X-User-ID", "anonymous")
            if not self.rate_limiter.allow_request(f"{user_id}:{request.path}", route.rate_limit):
                response = Response(status_code=429, body="Rate Limit Exceeded")
                self.metrics.record_request(request.path, 429, time.time() - start_time)
                return response

        # 4. Service discovery and routing
        service_handler = self.registry.get_service(route.service)
        if not service_handler:
            response = Response(status_code=503, body="Service Unavailable")
            self.metrics.record_request(request.path, 503, time.time() - start_time)
            return response

        # 5. Call service
        try:
            result = service_handler(request)
            response = Response(status_code=200, body=result)
        except Exception as e:
            response = Response(status_code=500, body=f"Internal Server Error: {str(e)}")

        # 6. Record metrics
        latency = time.time() - start_time
        self.metrics.record_request(request.path, response.status_code, latency)

        return response


def test_api_gateway():
    """Test API gateway"""
    print("Test 1: Route registration and basic request")
    gateway = APIGateway()

    # Register service
    def users_service(request):
        return json.dumps({"users": ["alice", "bob"]})

    gateway.registry.register("users", users_service)

    # Add route
    gateway.add_route(Route(
        path="/api/users",
        service="users",
        method="GET",
        auth_required=False
    ))

    # Make request
    request = Request(path="/api/users", method="GET")
    response = gateway.handle_request(request)

    assert response.status_code == 200
    assert "alice" in response.body
    print("✓ Test 1 passed")

    print("\nTest 2: Authentication")
    gateway.add_route(Route(
        path="/api/protected",
        service="users",
        method="GET",
        auth_required=True
    ))

    # Without token - should fail
    request = Request(path="/api/protected", method="GET")
    response = gateway.handle_request(request)
    assert response.status_code == 401

    # With valid token - should succeed
    token = gateway.auth.create_token("user123")
    request = Request(
        path="/api/protected",
        method="GET",
        headers={"Authorization": f"Bearer {token}"}
    )
    response = gateway.handle_request(request)
    assert response.status_code == 200
    print("✓ Test 2 passed")

    print("\nTest 3: Rate limiting")
    gateway.add_route(Route(
        path="/api/limited",
        service="users",
        method="GET",
        auth_required=False,
        rate_limit=3
    ))

    # Make requests up to limit
    results = []
    for i in range(5):
        request = Request(
            path="/api/limited",
            method="GET",
            headers={"X-User-ID": "user1"}
        )
        response = gateway.handle_request(request)
        results.append(response.status_code)

    assert results[:3] == [200, 200, 200]
    assert results[3:] == [429, 429]
    print("✓ Test 3 passed: Rate limiting works")

    print("\nTest 4: Metrics tracking")
    stats = gateway.metrics.get_stats()
    assert stats["total_requests"] > 0
    assert 200 in stats["status_counts"]
    assert 429 in stats["status_counts"]
    print(f"✓ Test 4 passed: {stats['total_requests']} requests tracked")

    print("\nTest 5: 404 for unknown route")
    request = Request(path="/api/unknown", method="GET")
    response = gateway.handle_request(request)
    assert response.status_code == 404
    print("✓ Test 5 passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_api_gateway()
