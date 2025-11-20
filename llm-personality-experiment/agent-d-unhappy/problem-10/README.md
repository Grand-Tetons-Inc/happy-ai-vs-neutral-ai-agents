# Problem 10: API Gateway Design and Implementation

## Problem Statement
Design API Gateway as single entry point for microservices: routing, auth, rate limiting, protocol translation, monitoring. Handle 100K+ requests/second.

## API Gateway Responsibilities

### 1. Request Routing
- Map incoming requests to backend services
- Path parameter extraction
- Query parameter forwarding
- Header management

### 2. Authentication & Authorization
- API key validation
- JWT token verification
- OAuth integration
- Permission checking
- Multi-tenant isolation

### 3. Rate Limiting
- Per-user limits
- Per-endpoint limits
- Different tiers (free, paid, enterprise)
- Burst handling

### 4. Load Balancing
- Round-robin
- Least connections
- Weighted distribution
- Health-based routing
- Geographic routing

### 5. Protocol Translation
- REST to gRPC
- HTTP/1.1 to HTTP/2
- WebSocket handling
- GraphQL federation

### 6. Request/Response Transformation
- Header injection
- Body transformation
- Error standardization
- Response aggregation (from multiple services)

### 7. Caching
- Response caching
- Cache invalidation
- Edge caching integration
- Conditional requests (ETags)

### 8. Security
- SSL/TLS termination
- Request validation
- SQL injection prevention
- XSS protection
- CORS handling

### 9. Monitoring & Logging
- Request/response logging
- Metrics collection
- Distributed tracing
- Error tracking
- Performance monitoring

### 10. Circuit Breaking
- Fail fast on unhealthy services
- Prevent cascade failures
- Graceful degradation
- Health checks

## Architecture

### High-Level Design
```
Client -> [CDN] -> [Load Balancer] -> [API Gateway Cluster] -> [Microservices]
                                              |
                                              v
                                    [Redis] [Metrics] [Logs]
```

### Components

**Gateway Core:**
- Request handler
- Router
- Middleware pipeline

**Auth Module:**
- API key store
- JWT validator
- Session manager

**Rate Limiter:**
- Token bucket / sliding window
- Distributed state (Redis)

**Service Registry:**
- Service discovery
- Health checking
- Load balancing

**Monitoring:**
- Metrics collector
- Request logger
- Trace aggregator

## Performance Optimization

### To Handle 100K+ req/sec:

**1. Async I/O**
- Non-blocking request handling
- Event loop (Node.js, async Python, etc.)
- Avoid thread-per-request

**2. Connection Pooling**
- Reuse connections to backend
- Keep-alive connections
- HTTP/2 multiplexing

**3. Caching**
- In-memory cache for hot paths
- Redis for distributed cache
- CDN for static content

**4. Horizontal Scaling**
- Stateless gateway instances
- Auto-scaling based on load
- Multiple availability zones

**5. Efficient Routing**
- Trie data structure for path matching
- Pre-compiled regex patterns
- O(1) hash-based lookups

**6. Minimize Latency**
- Keep gateway thin
- Avoid unnecessary transformations
- Batch operations where possible
- Use binary protocols (gRPC, protobuf)

**7. Resource Management**
- Circuit breakers
- Timeouts
- Bulkheads
- Request queuing with limits

## Technology Choices

### Production API Gateways

**Kong:**
- Built on Nginx
- Plugin architecture
- Mature, battle-tested
- Lua scripting

**AWS API Gateway:**
- Managed service
- Integrates with AWS ecosystem
- Auto-scaling
- Pay per request

**Envoy:**
- Modern, high-performance
- Service mesh integration
- gRPC native
- Advanced load balancing

**Traefik:**
- Cloud-native
- Kubernetes integration
- Auto-discovery
- Dashboard

**NGINX Plus:**
- Reverse proxy + gateway features
- High performance
- Advanced load balancing
- Commercial support

### Custom vs. Off-the-Shelf

**Use Custom When:**
- Very specific requirements
- Unique authentication needs
- Special protocol support
- Learning/experimentation

**Use Off-the-Shelf When:**
- Standard requirements
- Need proven reliability
- Limited engineering resources
- Want community support

## Implementation Patterns

### Middleware Pipeline
```python
request -> [CORS] -> [Auth] -> [Rate Limit] -> [Routing] -> Backend
response <- [Transform] <- [Cache] <- [Log] <- Backend
```

### Service Discovery
```python
# Static configuration
services = {
    "user-service": ["host1:8001", "host2:8001"],
    "order-service": ["host3:8002"]
}

# Dynamic with health checks
registry.register("user-service", "host1:8001")
registry.health_check()  # Periodically
instance = registry.get_healthy_instance("user-service")
```

### Authentication Flow
```python
1. Extract auth token from header
2. Validate token (check signature, expiry)
3. Load user permissions from cache/DB
4. Check if user has permission for endpoint
5. Add user context to request
6. Forward to backend
```

## Monitoring Strategy

### Metrics to Track
- **Latency:** p50, p95, p99 per endpoint
- **Throughput:** Requests per second
- **Error Rate:** 4xx, 5xx by endpoint
- **Cache Hit Rate:** Cache effectiveness
- **Backend Health:** Service availability
- **Rate Limit Hits:** Users hitting limits

### Logging
- **Access Logs:** All requests
- **Error Logs:** Errors and stack traces
- **Audit Logs:** Auth events
- **Performance Logs:** Slow requests

### Alerting
- High error rate (> 5%)
- High latency (p99 > SLA)
- Backend service down
- Rate of authentication failures

## Security Considerations

### Defense in Depth
1. **Network:** Firewall, DDoS protection
2. **Transport:** TLS/SSL
3. **Application:** Input validation, auth
4. **Data:** Encryption at rest

### Best Practices
- Always use HTTPS
- Validate all inputs
- Rate limit aggressively
- Log security events
- Regular security audits
- Keep dependencies updated
- Principle of least privilege

## Scalability Considerations

### Vertical Scaling (Per Instance)
- Optimize code paths
- Efficient data structures
- Minimize allocations
- Connection pooling

### Horizontal Scaling (More Instances)
- Stateless design
- Shared nothing architecture
- Distributed cache (Redis)
- Load balancer

### Database/Cache Scaling
- Redis cluster
- Read replicas
- Sharding by user/tenant
- Cache warming

## Implementation Notes

The provided solution includes:
- Request routing with path parameters
- API key authentication
- Rate limiting per user/endpoint
- Service registry with round-robin load balancing
- Request/response logging
- Metrics collection
- Middleware support

For production:
- Use proven gateway (Kong, AWS API Gateway, etc.)
- Implement proper async I/O
- Add distributed caching (Redis)
- Implement distributed tracing
- Add comprehensive monitoring
- Set up health checks
- Implement circuit breakers
- Add request queuing
- Implement proper TLS
- Add WAF integration
- Set up auto-scaling
