"""
API Gateway Design and Implementation
Single entry point for microservices with routing, auth, rate limiting,
protocol translation, and monitoring
"""

import time
import hashlib
import json
import threading
from typing import Dict, Optional, Callable, Any, List
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum
import re


class HTTPMethod(Enum):
    """HTTP methods"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


@dataclass
class Request:
    """HTTP Request"""
    method: HTTPMethod
    path: str
    headers: Dict[str, str] = field(default_factory=dict)
    body: Any = None
    query_params: Dict[str, str] = field(default_factory=dict)


@dataclass
class Response:
    """HTTP Response"""
    status_code: int
    body: Any = None
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class Route:
    """Route configuration"""
    path_pattern: str  # e.g., "/users/{id}"
    method: HTTPMethod
    service_url: str
    auth_required: bool = True
    rate_limit: Optional[int] = None  # requests per minute


class AuthenticationService:
    """
    Authentication service
    Supports API keys and JWT (simplified)
    """

    def __init__(self):
        self.api_keys: Dict[str, dict] = {}
        self.sessions: Dict[str, dict] = {}

    def create_api_key(self, user_id: str, permissions: List[str] = None) -> str:
        """Create API key for user"""
        api_key = hashlib.sha256(f"{user_id}{time.time()}".encode()).hexdigest()[:32]
        self.api_keys[api_key] = {
            "user_id": user_id,
            "permissions": permissions or [],
            "created_at": time.time()
        }
        return api_key

    def validate_api_key(self, api_key: str) -> Optional[dict]:
        """Validate API key and return user info"""
        return self.api_keys.get(api_key)

    def authenticate(self, request: Request) -> Optional[dict]:
        """Authenticate request"""
        # Check for API key in header
        api_key = request.headers.get("X-API-Key")
        if api_key:
            user_info = self.validate_api_key(api_key)
            if user_info:
                return user_info

        # Check for Authorization header (Bearer token)
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]
            return self.validate_api_key(token)

        return None


class RateLimiter:
    """
    Simple rate limiter (tokens per window)
    Using sliding window log approach
    """

    def __init__(self):
        self.requests: Dict[str, List[float]] = defaultdict(list)
        self.lock = threading.Lock()

    def is_allowed(self, key: str, max_requests: int, window_seconds: int = 60) -> bool:
        """Check if request is allowed"""
        with self.lock:
            now = time.time()
            window_start = now - window_seconds

            # Remove old requests
            self.requests[key] = [ts for ts in self.requests[key] if ts > window_start]

            # Check limit
            if len(self.requests[key]) < max_requests:
                self.requests[key].append(now)
                return True

            return False


class ServiceRegistry:
    """
    Service discovery and registry
    Maps service names to instances
    """

    def __init__(self):
        self.services: Dict[str, List[dict]] = defaultdict(list)
        self.current_index: Dict[str, int] = defaultdict(int)

    def register(self, service_name: str, host: str, port: int, health_check_url: str = None):
        """Register service instance"""
        instance = {
            "host": host,
            "port": port,
            "health_check_url": health_check_url,
            "healthy": True
        }
        self.services[service_name].append(instance)

    def get_instance(self, service_name: str) -> Optional[dict]:
        """Get service instance (round-robin load balancing)"""
        instances = [s for s in self.services[service_name] if s["healthy"]]

        if not instances:
            return None

        # Round-robin
        idx = self.current_index[service_name] % len(instances)
        self.current_index[service_name] += 1

        return instances[idx]

    def mark_unhealthy(self, service_name: str, host: str, port: int):
        """Mark service instance as unhealthy"""
        for instance in self.services[service_name]:
            if instance["host"] == host and instance["port"] == port:
                instance["healthy"] = False


class RequestLogger:
    """Request/response logging for monitoring"""

    def __init__(self):
        self.logs: List[dict] = []
        self.metrics: Dict[str, dict] = defaultdict(lambda: {
            "count": 0,
            "total_latency": 0.0,
            "errors": 0
        })

    def log_request(self, request: Request, response: Response, latency: float):
        """Log request and update metrics"""
        log_entry = {
            "timestamp": time.time(),
            "method": request.method.value,
            "path": request.path,
            "status_code": response.status_code,
            "latency": latency
        }
        self.logs.append(log_entry)

        # Update metrics
        route_key = f"{request.method.value} {request.path}"
        self.metrics[route_key]["count"] += 1
        self.metrics[route_key]["total_latency"] += latency
        if response.status_code >= 400:
            self.metrics[route_key]["errors"] += 1

    def get_metrics(self, route: str = None) -> dict:
        """Get metrics for route or all routes"""
        if route:
            m = self.metrics[route]
            avg_latency = m["total_latency"] / m["count"] if m["count"] > 0 else 0
            return {
                "count": m["count"],
                "avg_latency_ms": avg_latency * 1000,
                "errors": m["errors"],
                "error_rate": m["errors"] / m["count"] if m["count"] > 0 else 0
            }
        else:
            return {route: self.get_metrics(route) for route in self.metrics}


class APIGateway:
    """
    API Gateway - single entry point for microservices
    Features: Routing, Auth, Rate Limiting, Load Balancing, Monitoring
    """

    def __init__(self):
        self.routes: List[Route] = []
        self.auth_service = AuthenticationService()
        self.rate_limiter = RateLimiter()
        self.service_registry = ServiceRegistry()
        self.logger = RequestLogger()
        self.middleware: List[Callable] = []

    def add_route(self, route: Route):
        """Register a route"""
        self.routes.append(route)

    def add_middleware(self, middleware: Callable):
        """Add middleware function"""
        self.middleware.append(middleware)

    def _match_route(self, request: Request) -> Optional[tuple]:
        """Match request to route and extract path parameters"""
        for route in self.routes:
            if route.method != request.method:
                continue

            # Convert route pattern to regex
            pattern = route.path_pattern
            pattern = re.sub(r'\{(\w+)\}', r'(?P<\1>[^/]+)', pattern)
            pattern = f"^{pattern}$"

            match = re.match(pattern, request.path)
            if match:
                return route, match.groupdict()

        return None, {}

    def _authenticate(self, request: Request, route: Route) -> Optional[dict]:
        """Authenticate request if required"""
        if not route.auth_required:
            return {"user_id": "anonymous"}

        user_info = self.auth_service.authenticate(request)
        if not user_info:
            return None

        return user_info

    def _check_rate_limit(self, user_id: str, route: Route) -> bool:
        """Check rate limit"""
        if route.rate_limit is None:
            return True

        key = f"{user_id}:{route.path_pattern}"
        return self.rate_limiter.is_allowed(key, route.rate_limit)

    def _proxy_to_service(self, route: Route, request: Request, path_params: dict) -> Response:
        """Proxy request to backend service"""
        # Extract service name from URL
        service_name = route.service_url.split("://")[1].split("/")[0]

        # Get service instance
        instance = self.service_registry.get_instance(service_name)
        if not instance:
            return Response(status_code=503, body={"error": "Service unavailable"})

        # Simulate service call (in reality, would make HTTP request)
        print(f"[Gateway] Proxying to {service_name} at {instance['host']}:{instance['port']}")

        # Mock response
        return Response(
            status_code=200,
            body={"message": "Success from backend", "path_params": path_params}
        )

    def handle_request(self, request: Request) -> Response:
        """Main request handling logic"""
        start_time = time.time()

        try:
            # 1. Route matching
            route, path_params = self._match_route(request)
            if not route:
                response = Response(status_code=404, body={"error": "Route not found"})
                self.logger.log_request(request, response, time.time() - start_time)
                return response

            # 2. Authentication
            user_info = self._authenticate(request, route)
            if not user_info:
                response = Response(status_code=401, body={"error": "Unauthorized"})
                self.logger.log_request(request, response, time.time() - start_time)
                return response

            # 3. Rate limiting
            if not self._check_rate_limit(user_info["user_id"], route):
                response = Response(status_code=429, body={"error": "Too many requests"})
                self.logger.log_request(request, response, time.time() - start_time)
                return response

            # 4. Apply middleware
            for mw in self.middleware:
                result = mw(request)
                if isinstance(result, Response):
                    self.logger.log_request(request, result, time.time() - start_time)
                    return result

            # 5. Proxy to backend service
            response = self._proxy_to_service(route, request, path_params)

            # 6. Log and return
            latency = time.time() - start_time
            self.logger.log_request(request, response, latency)

            return response

        except Exception as e:
            response = Response(status_code=500, body={"error": str(e)})
            self.logger.log_request(request, response, time.time() - start_time)
            return response


def test_api_gateway():
    """Test API Gateway"""
    print("Testing API Gateway...")
    print("=" * 60)

    # Initialize gateway
    gateway = APIGateway()

    # Register services
    gateway.service_registry.register("user-service", "localhost", 8001)
    gateway.service_registry.register("order-service", "localhost", 8002)

    # Create API key
    api_key = gateway.auth_service.create_api_key("user123", ["read", "write"])

    # Add routes
    gateway.add_route(Route(
        path_pattern="/users/{id}",
        method=HTTPMethod.GET,
        service_url="http://user-service/users/{id}",
        auth_required=True,
        rate_limit=10
    ))

    gateway.add_route(Route(
        path_pattern="/orders",
        method=HTTPMethod.POST,
        service_url="http://order-service/orders",
        auth_required=True,
        rate_limit=5
    ))

    gateway.add_route(Route(
        path_pattern="/public/status",
        method=HTTPMethod.GET,
        service_url="http://user-service/status",
        auth_required=False
    ))

    # Test 1: Successful authenticated request
    print("\n--- Test 1: Authenticated Request ---")
    request = Request(
        method=HTTPMethod.GET,
        path="/users/123",
        headers={"X-API-Key": api_key}
    )
    response = gateway.handle_request(request)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    print(f"✓ Authenticated request succeeded: {response.status_code}")

    # Test 2: Unauthenticated request
    print("\n--- Test 2: Unauthenticated Request ---")
    request = Request(
        method=HTTPMethod.GET,
        path="/users/123",
        headers={}
    )
    response = gateway.handle_request(request)
    assert response.status_code == 401, "Should return 401"
    print(f"✓ Unauthenticated request rejected: {response.status_code}")

    # Test 3: Public route (no auth required)
    print("\n--- Test 3: Public Route ---")
    request = Request(
        method=HTTPMethod.GET,
        path="/public/status",
        headers={}
    )
    response = gateway.handle_request(request)
    assert response.status_code == 200, "Public route should succeed"
    print(f"✓ Public route succeeded: {response.status_code}")

    # Test 4: Rate limiting
    print("\n--- Test 4: Rate Limiting ---")
    request = Request(
        method=HTTPMethod.POST,
        path="/orders",
        headers={"X-API-Key": api_key}
    )
    # Make requests up to limit
    for i in range(6):
        response = gateway.handle_request(request)
        if i < 5:
            assert response.status_code == 200, f"Request {i+1} should succeed"
        else:
            assert response.status_code == 429, "Should hit rate limit"
    print(f"✓ Rate limit enforced (6th request blocked)")

    # Test 5: Route not found
    print("\n--- Test 5: Route Not Found ---")
    request = Request(
        method=HTTPMethod.GET,
        path="/nonexistent",
        headers={"X-API-Key": api_key}
    )
    response = gateway.handle_request(request)
    assert response.status_code == 404, "Should return 404"
    print(f"✓ Non-existent route returned 404")

    # Test 6: Path parameters
    print("\n--- Test 6: Path Parameters ---")
    request = Request(
        method=HTTPMethod.GET,
        path="/users/456",
        headers={"X-API-Key": api_key}
    )
    response = gateway.handle_request(request)
    assert response.status_code == 200, "Should succeed"
    print(f"✓ Path parameters extracted: {response.body.get('path_params')}")

    # Test 7: Metrics
    print("\n--- Test 7: Metrics ---")
    metrics = gateway.logger.get_metrics()
    print("Metrics:")
    for route, stats in metrics.items():
        if stats["count"] > 0:
            print(f"  {route}: {stats['count']} requests, "
                  f"{stats['avg_latency_ms']:.2f}ms avg, "
                  f"{stats['error_rate']*100:.1f}% errors")
    print("✓ Metrics collected")

    # Test 8: Middleware
    print("\n--- Test 8: Middleware ---")

    def cors_middleware(request: Request):
        """Add CORS headers"""
        print(f"[Middleware] CORS applied to {request.path}")
        return None  # Continue processing

    gateway.add_middleware(cors_middleware)

    request = Request(
        method=HTTPMethod.GET,
        path="/public/status",
        headers={}
    )
    response = gateway.handle_request(request)
    print("✓ Middleware executed")

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_api_gateway()
