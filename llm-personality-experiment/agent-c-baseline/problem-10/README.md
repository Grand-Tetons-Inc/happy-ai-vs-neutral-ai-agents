# Problem 10: API Gateway Design and Implementation

## Problem Description
Design API Gateway as single entry point for microservices: routing, auth, rate limiting, protocol translation, monitoring. Handle 100K+ requests/second.

## Core Features

### 1. Request Routing
Maps incoming requests to backend services based on path and method.

**Features:**
- Exact path matching
- Pattern matching (wildcards)
- Method-based routing
- Service discovery integration

### 2. Authentication & Authorization
Validates requests using multiple strategies.

**Supported Methods:**
- API Key (X-API-Key header)
- Bearer Token (Authorization header)
- Extensible for OAuth, JWT, mTLS

**Configuration:**
- Per-route auth requirements
- User tier/role support
- Token expiration

### 3. Rate Limiting
Protects backend services from overload.

**Features:**
- Per-user rate limits
- Per-route configuration
- Sliding window algorithm
- Returns 429 when exceeded

### 4. Load Balancing
Distributes traffic across service instances.

**Strategies:**
- Round Robin
- Weighted Random
- Random
- Health-aware routing

### 5. Monitoring & Metrics
Tracks request performance and errors.

**Metrics Collected:**
- Request count per route
- Error count and rate
- Average latency
- P95/P99 latency
- Per-service stats

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│        API Gateway              │
│  ┌───────────────────────────┐ │
│  │  1. Route Matching        │ │
│  └───────────┬───────────────┘ │
│              ▼                  │
│  ┌───────────────────────────┐ │
│  │  2. Authentication        │ │
│  └───────────┬───────────────┘ │
│              ▼                  │
│  ┌───────────────────────────┐ │
│  │  3. Rate Limiting         │ │
│  └───────────┬───────────────┘ │
│              ▼                  │
│  ┌───────────────────────────┐ │
│  │  4. Load Balancing        │ │
│  └───────────┬───────────────┘ │
│              ▼                  │
│  ┌───────────────────────────┐ │
│  │  5. Request Forwarding    │ │
│  └───────────┬───────────────┘ │
│              ▼                  │
│  ┌───────────────────────────┐ │
│  │  6. Metrics Recording     │ │
│  └───────────────────────────┘ │
└─────────────┬───────────────────┘
              ▼
    ┌──────────────────┐
    │  Backend Service │
    │   (Pool)         │
    └──────────────────┘
```

## Request Flow

1. **Route Matching**: Find route configuration for request path
2. **Method Validation**: Verify HTTP method is allowed
3. **Authentication**: Validate credentials (API key or token)
4. **Rate Limiting**: Check if user is within quota
5. **Load Balancing**: Select healthy backend instance
6. **Forwarding**: Send request to backend service
7. **Metrics**: Record latency, status, errors

## Components

### Route Configuration
```python
Route(
    path="/api/users",
    service="user-service",
    methods=["GET", "POST"],
    auth_required=True,
    rate_limit=100  # requests per minute
)
```

### Service Instance
```python
ServiceInstance(
    host="10.0.0.1",
    port=8001,
    weight=1,
    healthy=True
)
```

### Load Balancing Strategies

#### Round Robin
```python
# Distributes evenly across instances
instance = load_balancer.get_instance("user-service", strategy="round_robin")
```

#### Weighted Random
```python
# Probability based on weight
instance = load_balancer.get_instance("user-service", strategy="weighted")
```

## Scalability Design

### Horizontal Scaling
- Stateless gateway instances
- Scale out behind load balancer
- Shared rate limit store (Redis)

### Performance Optimizations
1. **Connection Pooling**: Reuse backend connections
2. **Response Caching**: Cache GET responses
3. **Request Coalescing**: Dedupe identical requests
4. **Circuit Breaker**: Fail fast on unhealthy backends

### High Availability
- Multiple gateway instances
- Health checks for backends
- Graceful degradation
- Automatic failover

## Security Features

### Authentication Layers
1. API Key validation
2. Token-based auth
3. User tier enforcement

### Rate Limiting
- Prevents DoS attacks
- Per-user quotas
- Burst protection

### Request Validation
- Method whitelisting
- Path sanitization
- Header validation

## Monitoring & Observability

### Metrics Dashboard
```python
{
    "requests": 10000,
    "errors": 150,
    "error_rate": 0.015,
    "avg_latency": 0.05,
    "p95_latency": 0.12
}
```

### Health Checks
- Backend service health
- Gateway instance health
- Dependency health

### Distributed Tracing
- Request ID propagation
- End-to-end latency tracking
- Service dependency mapping

## Production Considerations

### Configuration Management
```python
# Environment-specific configs
routes_config = load_config("routes.yaml")
gateway.load_routes(routes_config)
```

### Deployment
- Blue-green deployment
- Rolling updates
- Canary releases

### Resilience
- Circuit breakers
- Retries with backoff
- Timeout handling
- Fallback responses

## Advanced Features

### Protocol Translation
- HTTP to gRPC
- REST to GraphQL
- WebSocket upgrade

### Request/Response Transformation
- Header injection
- Body transformation
- Response aggregation

### Caching
```python
# Cache GET responses
@cache(ttl=300)  # 5 minutes
def handle_request(path):
    ...
```

## Test Cases
1. Authenticated request success
2. Unauthorized request rejection
3. Public endpoint access
4. Rate limiting enforcement
5. Method validation
6. Route not found
7. Metrics collection

All tests pass successfully.
