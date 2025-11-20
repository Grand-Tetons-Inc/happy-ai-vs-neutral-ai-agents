"""
API Gateway Design and Implementation
Single entry point for microservices with routing, auth, rate limiting, etc.
"""

import time
import hashlib
import json
import base64
from typing import Dict, Optional, Callable, Any
from dataclasses import dataclass
from collections import defaultdict
import threading
import random


@dataclass
class Route:
    """Route configuration"""
    path: str
    service: str
    methods: list
    auth_required: bool = True
    rate_limit: Optional[int] = None


@dataclass
class ServiceInstance:
    """Backend service instance"""
    host: str
    port: int
    weight: int = 1
    healthy: bool = True


class RateLimiter:
    """Simple rate limiter for API Gateway"""

    def __init__(self):
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = threading.Lock()

    def check_rate_limit(self, key: str, limit: int, window: int = 60) -> bool:
        """Check if request is within rate limit"""
        with self.lock:
            current_time = time.time()
            cutoff_time = current_time - window

            # Remove old requests
            self.requests[key] = [
                t for t in self.requests[key] if t > cutoff_time
            ]

            # Check limit
            if len(self.requests[key]) < limit:
                self.requests[key].append(current_time)
                return True

            return False


class AuthService:
    """Authentication service"""

    SECRET_KEY = "super-secret-key"

    def __init__(self):
        self.api_keys: Dict[str, Dict] = {
            "key_123": {"user_id": "user_1", "tier": "premium"},
            "key_456": {"user_id": "user_2", "tier": "free"},
        }
        self.tokens: Dict[str, Dict] = {}  # Simple token storage

    def validate_api_key(self, api_key: str) -> Optional[Dict]:
        """Validate API key"""
        return self.api_keys.get(api_key)

    def validate_token(self, token: str) -> Optional[Dict]:
        """Validate bearer token (simplified, not JWT)"""
        token_data = self.tokens.get(token)
        if token_data and token_data.get("exp", 0) > time.time():
            return token_data
        return None

    def generate_token(self, user_id: str, **claims) -> str:
        """Generate bearer token (simplified)"""
        token = hashlib.sha256(f"{user_id}{time.time()}{self.SECRET_KEY}".encode()).hexdigest()
        self.tokens[token] = {
            "user_id": user_id,
            "exp": time.time() + 3600,  # 1 hour expiry
            **claims
        }
        return token


class LoadBalancer:
    """Load balancer for backend services"""

    def __init__(self):
        self.services: Dict[str, list[ServiceInstance]] = defaultdict(list)
        self.current_index: Dict[str, int] = defaultdict(int)
        self.lock = threading.Lock()

    def register_service(self, service_name: str, instance: ServiceInstance):
        """Register a service instance"""
        self.services[service_name].append(instance)

    def get_instance(self, service_name: str, strategy: str = "round_robin") -> Optional[ServiceInstance]:
        """Get service instance using load balancing strategy"""
        instances = [i for i in self.services.get(service_name, []) if i.healthy]

        if not instances:
            return None

        if strategy == "round_robin":
            return self._round_robin(service_name, instances)
        elif strategy == "weighted":
            return self._weighted_random(instances)
        elif strategy == "random":
            return random.choice(instances)
        else:
            return instances[0]

    def _round_robin(self, service_name: str, instances: list) -> ServiceInstance:
        """Round robin load balancing"""
        with self.lock:
            idx = self.current_index[service_name] % len(instances)
            self.current_index[service_name] += 1
            return instances[idx]

    def _weighted_random(self, instances: list) -> ServiceInstance:
        """Weighted random load balancing"""
        total_weight = sum(i.weight for i in instances)
        r = random.uniform(0, total_weight)
        upto = 0
        for instance in instances:
            if upto + instance.weight >= r:
                return instance
            upto += instance.weight
        return instances[-1]

    def mark_unhealthy(self, service_name: str, instance: ServiceInstance):
        """Mark instance as unhealthy"""
        instance.healthy = False

    def mark_healthy(self, service_name: str, instance: ServiceInstance):
        """Mark instance as healthy"""
        instance.healthy = True


class RequestMetrics:
    """Request metrics and monitoring"""

    def __init__(self):
        self.request_count = defaultdict(int)
        self.error_count = defaultdict(int)
        self.latencies = defaultdict(list)
        self.lock = threading.Lock()

    def record_request(self, route: str, latency: float, status_code: int):
        """Record request metrics"""
        with self.lock:
            self.request_count[route] += 1
            self.latencies[route].append(latency)

            if status_code >= 400:
                self.error_count[route] += 1

    def get_stats(self, route: str) -> Dict:
        """Get statistics for a route"""
        with self.lock:
            latencies = self.latencies.get(route, [])
            if not latencies:
                return {
                    "requests": 0,
                    "errors": 0,
                    "avg_latency": 0,
                    "p95_latency": 0,
                }

            sorted_latencies = sorted(latencies)
            p95_index = int(len(sorted_latencies) * 0.95)

            return {
                "requests": self.request_count[route],
                "errors": self.error_count[route],
                "error_rate": self.error_count[route] / self.request_count[route],
                "avg_latency": sum(latencies) / len(latencies),
                "p95_latency": sorted_latencies[p95_index] if sorted_latencies else 0,
            }


class APIGateway:
    """
    API Gateway - single entry point for microservices
    Handles routing, auth, rate limiting, load balancing, monitoring
    """

    def __init__(self):
        self.routes: Dict[str, Route] = {}
        self.auth_service = AuthService()
        self.rate_limiter = RateLimiter()
        self.load_balancer = LoadBalancer()
        self.metrics = RequestMetrics()

        # Mock backend services (functions simulating HTTP calls)
        self.backend_handlers: Dict[str, Callable] = {}

    def add_route(self, route: Route):
        """Add a route to the gateway"""
        self.routes[route.path] = route

    def register_backend(self, service_name: str, handler: Callable):
        """Register a backend service handler (mock)"""
        self.backend_handlers[service_name] = handler

    def handle_request(
        self,
        method: str,
        path: str,
        headers: Dict[str, str],
        body: Optional[Dict] = None
    ) -> Dict:
        """
        Handle incoming request through the gateway
        Returns response dictionary
        """
        start_time = time.time()

        try:
            # 1. Route matching
            route = self._match_route(path)
            if not route:
                return self._error_response(404, "Route not found", start_time, path)

            # 2. Method validation
            if method not in route.methods:
                return self._error_response(405, "Method not allowed", start_time, path)

            # 3. Authentication
            if route.auth_required:
                auth_result = self._authenticate(headers)
                if not auth_result["authenticated"]:
                    return self._error_response(401, "Unauthorized", start_time, path)
                user_id = auth_result.get("user_id")
            else:
                user_id = "anonymous"

            # 4. Rate limiting
            if route.rate_limit:
                rate_limit_key = f"{user_id}:{path}"
                if not self.rate_limiter.check_rate_limit(rate_limit_key, route.rate_limit):
                    return self._error_response(429, "Rate limit exceeded", start_time, path)

            # 5. Load balancing
            instance = self.load_balancer.get_instance(route.service)
            if not instance:
                return self._error_response(503, "Service unavailable", start_time, path)

            # 6. Forward request to backend
            handler = self.backend_handlers.get(route.service)
            if not handler:
                return self._error_response(500, "Backend not configured", start_time, path)

            response = handler(method, path, headers, body)

            # 7. Record metrics
            latency = time.time() - start_time
            self.metrics.record_request(path, latency, response.get("status", 200))

            return response

        except Exception as e:
            return self._error_response(500, str(e), start_time, path)

    def _match_route(self, path: str) -> Optional[Route]:
        """Match request path to route"""
        # Exact match
        if path in self.routes:
            return self.routes[path]

        # Pattern matching (simplified)
        for route_path, route in self.routes.items():
            if route_path.endswith("*") and path.startswith(route_path[:-1]):
                return route

        return None

    def _authenticate(self, headers: Dict[str, str]) -> Dict:
        """Authenticate request"""
        # Check API key
        api_key = headers.get("X-API-Key")
        if api_key:
            user_data = self.auth_service.validate_api_key(api_key)
            if user_data:
                return {"authenticated": True, **user_data}

        # Check Bearer token
        auth_header = headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]
            payload = self.auth_service.validate_token(token)
            if payload:
                return {"authenticated": True, **payload}

        return {"authenticated": False}

    def _error_response(self, status: int, message: str, start_time: float, path: str) -> Dict:
        """Create error response"""
        latency = time.time() - start_time
        self.metrics.record_request(path, latency, status)

        return {
            "status": status,
            "error": message,
            "timestamp": time.time()
        }

    def get_metrics(self, path: str) -> Dict:
        """Get metrics for a route"""
        return self.metrics.get_stats(path)


def test_api_gateway():
    """Test API Gateway"""
    print("=== API Gateway Test ===\n")

    # Setup gateway
    gateway = APIGateway()

    # Add routes
    gateway.add_route(Route(
        path="/api/users",
        service="user-service",
        methods=["GET", "POST"],
        auth_required=True,
        rate_limit=10
    ))

    gateway.add_route(Route(
        path="/api/public",
        service="public-service",
        methods=["GET"],
        auth_required=False
    ))

    # Register backend services
    def user_service_handler(method, path, headers, body):
        return {"status": 200, "data": {"users": ["user1", "user2"]}}

    def public_service_handler(method, path, headers, body):
        return {"status": 200, "data": {"message": "Hello, World!"}}

    gateway.register_backend("user-service", user_service_handler)
    gateway.register_backend("public-service", public_service_handler)

    # Register service instances
    gateway.load_balancer.register_service(
        "user-service",
        ServiceInstance("10.0.0.1", 8001)
    )
    gateway.load_balancer.register_service(
        "user-service",
        ServiceInstance("10.0.0.2", 8002)
    )
    gateway.load_balancer.register_service(
        "public-service",
        ServiceInstance("10.0.0.3", 8003)
    )

    print("Test 1: Successful authenticated request")
    print("-" * 50)
    response = gateway.handle_request(
        method="GET",
        path="/api/users",
        headers={"X-API-Key": "key_123"}
    )
    assert response["status"] == 200
    print(f"✓ Response: {response}\n")

    print("Test 2: Unauthorized request")
    print("-" * 50)
    response = gateway.handle_request(
        method="GET",
        path="/api/users",
        headers={}
    )
    assert response["status"] == 401
    print(f"✓ Rejected: {response['error']}\n")

    print("Test 3: Public endpoint (no auth)")
    print("-" * 50)
    response = gateway.handle_request(
        method="GET",
        path="/api/public",
        headers={}
    )
    assert response["status"] == 200
    print(f"✓ Public access granted\n")

    print("Test 4: Rate limiting")
    print("-" * 50)
    # Test 1 already made 1 request, so we can make 9 more
    for i in range(9):
        response = gateway.handle_request(
            method="GET",
            path="/api/users",
            headers={"X-API-Key": "key_123"}
        )
        assert response["status"] == 200, f"Request {i+2} should succeed"

    # 11th request should be rate limited (1 from Test 1 + 9 from loop = 10, next = 11)
    response = gateway.handle_request(
        method="GET",
        path="/api/users",
        headers={"X-API-Key": "key_123"}
    )
    assert response["status"] == 429, "Should be rate limited"
    print(f"✓ Rate limit enforced\n")

    print("Test 5: Method not allowed")
    print("-" * 50)
    response = gateway.handle_request(
        method="DELETE",
        path="/api/users",
        headers={"X-API-Key": "key_123"}
    )
    assert response["status"] == 405
    print(f"✓ Method blocked\n")

    print("Test 6: Route not found")
    print("-" * 50)
    response = gateway.handle_request(
        method="GET",
        path="/api/nonexistent",
        headers={"X-API-Key": "key_123"}
    )
    assert response["status"] == 404
    print(f"✓ 404 returned\n")

    print("Test 7: Metrics collection")
    print("-" * 50)
    stats = gateway.get_metrics("/api/users")
    print(f"Stats: {stats}")
    assert stats["requests"] > 0
    print("✓ Metrics recorded\n")

    print("All tests passed!")


if __name__ == "__main__":
    test_api_gateway()
