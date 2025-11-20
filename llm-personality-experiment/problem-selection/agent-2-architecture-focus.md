# Architecture and System Design Problems
## Problem Selection Agent #2 - Architecture Focus

This document contains 8 medium-to-difficult problems focused on software architecture patterns, system design principles, scalability, and distributed systems.

---

## Problem 1: Design a URL Shortener Service

### Problem Statement
Design a URL shortening service (like bit.ly or TinyURL) that can handle millions of URLs and billions of redirects per day. The system should:
- Accept long URLs and return short, unique identifiers
- Redirect users from short URLs to original URLs with minimal latency
- Track analytics (click counts, geographic data, timestamps)
- Support custom aliases when available
- Handle high read/write ratios (reads >> writes)

### Difficulty Level
**Medium-Difficult**

### Key Architectural Decisions
1. **Database Selection**: SQL vs NoSQL, partitioning strategy
2. **URL Generation Strategy**: Hash-based vs counter-based vs base62 encoding
3. **Caching Strategy**: What to cache, cache invalidation, TTL policies
4. **Scalability Approach**: Horizontal scaling, load balancing, read replicas
5. **Storage Optimization**: How to handle collision detection and resolution
6. **Analytics Architecture**: Real-time vs batch processing for tracking

### Why This Tests Design Ability
- Requires understanding of CAP theorem and consistency trade-offs
- Tests ability to design for extreme read-heavy workloads
- Challenges thinking about data partitioning and sharding strategies
- Exposes understanding of caching layers and CDN integration
- Requires consideration of single points of failure

### Key Concepts Tested
- Database sharding and partitioning
- Caching strategies (CDN, application-level, database)
- Load balancing and horizontal scaling
- Hash functions and collision handling
- Read/write optimization patterns
- Analytics and metrics collection architecture

---

## Problem 2: Event-Driven Microservices E-Commerce Platform

### Problem Statement
Design an event-driven microservices architecture for an e-commerce platform with the following services:
- Order Service
- Inventory Service
- Payment Service
- Notification Service
- Shipping Service

The system must handle distributed transactions (e.g., order placement requires inventory check, payment processing, and notification) while maintaining eventual consistency. Design the event flow, message patterns, and failure handling mechanisms.

### Difficulty Level
**Difficult**

### Key Architectural Decisions
1. **Event Bus Selection**: Message queue vs event streaming (Kafka, RabbitMQ, etc.)
2. **Event Schema Design**: Event versioning, backward compatibility
3. **Consistency Model**: Saga pattern vs event sourcing vs 2PC
4. **Idempotency Handling**: Duplicate event detection and handling
5. **Service Boundaries**: Defining bounded contexts and data ownership
6. **Failure Scenarios**: Dead letter queues, retry policies, compensation logic
7. **Event Ordering**: Guaranteeing order when necessary, handling out-of-order events

### Why This Tests Design Ability
- Tests understanding of distributed transaction challenges
- Requires knowledge of asynchronous communication patterns
- Challenges thinking about eventual consistency and its implications
- Exposes understanding of service boundaries and domain-driven design
- Tests ability to design for failure and recovery scenarios

### Key Concepts Tested
- Event-driven architecture (EDA)
- Saga pattern for distributed transactions
- Event sourcing and CQRS
- Message queue patterns and guarantees
- Idempotency and exactly-once processing
- Service decomposition and bounded contexts
- Compensation and rollback strategies

---

## Problem 3: Distributed Rate Limiter

### Problem Statement
Design a distributed rate limiting system that can enforce different rate limit policies across multiple application servers. Requirements:
- Support multiple rate limit strategies (fixed window, sliding window, token bucket)
- Handle millions of requests per second
- Provide near real-time enforcement (< 10ms overhead)
- Support different rate limit tiers (free, premium, enterprise)
- Work across distributed application instances
- Allow dynamic rate limit updates without restart

### Difficulty Level
**Medium-Difficult**

### Key Architectural Decisions
1. **Storage Backend**: Redis, in-memory, hybrid approach
2. **Algorithm Choice**: Token bucket vs leaky bucket vs sliding window
3. **Synchronization Strategy**: Centralized vs distributed counting
4. **Consistency Requirements**: Strong vs eventual consistency trade-offs
5. **Performance Optimization**: Local caching, batching, pre-computation
6. **Scalability Pattern**: Sharding strategy, hot key handling
7. **Configuration Management**: How to distribute and update rate limit policies

### Why This Tests Design Ability
- Requires balancing consistency with performance
- Tests understanding of distributed systems synchronization
- Challenges thinking about race conditions and atomic operations
- Exposes knowledge of different rate limiting algorithms
- Requires consideration of network latency and failures

### Key Concepts Tested
- Distributed systems coordination
- Rate limiting algorithms and their trade-offs
- Redis/in-memory data structures
- Atomic operations and race conditions
- Performance vs accuracy trade-offs
- Horizontal scaling patterns
- Hot key and thundering herd problems

---

## Problem 4: Multi-Tenant SaaS Platform Architecture

### Problem Statement
Design the architecture for a multi-tenant SaaS application (like Salesforce or Slack) that serves thousands of organizations. Each tenant should have:
- Data isolation and security
- Custom configurations and feature flags
- Variable resource allocation based on pricing tier
- Ability to scale independently
- Shared infrastructure for cost efficiency

Address tenant isolation strategies, database design, resource allocation, and how to handle one tenant's issues without affecting others.

### Difficulty Level
**Difficult**

### Key Architectural Decisions
1. **Tenant Isolation Model**: Database per tenant vs schema per tenant vs shared tables with tenant_id
2. **Resource Allocation**: Dedicated resources vs shared with quotas vs hybrid
3. **Data Partitioning**: Sharding strategy, tenant colocation
4. **Configuration Management**: Feature flags, tenant-specific settings
5. **Noisy Neighbor Problem**: Rate limiting, resource quotas, circuit breakers
6. **Security Boundaries**: Authentication, authorization, data encryption
7. **Migration Strategy**: Moving tenants between shards/databases

### Why This Tests Design Ability
- Tests understanding of complex isolation requirements
- Requires balancing security with cost efficiency
- Challenges thinking about scalability at multiple dimensions
- Exposes knowledge of resource management and fair allocation
- Tests ability to design for operational complexity

### Key Concepts Tested
- Multi-tenancy patterns and trade-offs
- Database isolation strategies
- Resource quotas and throttling
- Security and data isolation
- Horizontal and vertical scaling
- Noisy neighbor mitigation
- Configuration and feature management
- Cost optimization strategies

---

## Problem 5: Circuit Breaker and Resilience Patterns

### Problem Statement
Implement a comprehensive resilience layer for a microservices-based application. The system should protect services from cascading failures using:
- Circuit Breaker pattern
- Retry logic with exponential backoff
- Bulkhead pattern for resource isolation
- Timeout management
- Fallback mechanisms

Design how these patterns interact, when each should be applied, and how to monitor and configure them dynamically. Include failure detection, recovery, and health check mechanisms.

### Difficulty Level
**Medium**

### Key Architectural Decisions
1. **Circuit States**: Definition of open, half-open, closed states and transitions
2. **Failure Threshold**: What constitutes a failure, error rate calculations
3. **Retry Strategy**: Which failures to retry, backoff algorithms
4. **Bulkhead Design**: Thread pools vs semaphores, resource allocation
5. **Fallback Logic**: Cached responses vs degraded functionality vs default values
6. **Monitoring Integration**: Metrics, alerting, dashboards
7. **Configuration**: Static vs dynamic, per-service vs global settings

### Why This Tests Design Ability
- Tests understanding of failure modes in distributed systems
- Requires knowledge of when and how to apply different patterns
- Challenges thinking about the interaction between resilience patterns
- Exposes understanding of trade-offs (availability vs consistency)
- Tests ability to design observable and debuggable systems

### Key Concepts Tested
- Circuit Breaker pattern implementation
- Retry and backoff strategies
- Bulkhead pattern for isolation
- Timeout and deadline propagation
- Fallback and degradation strategies
- Failure detection and health checks
- Metrics and observability
- Pattern composition and interaction

---

## Problem 6: Multi-Layer Caching Strategy

### Problem Statement
Design a comprehensive caching strategy for a high-traffic web application with multiple layers:
- Browser caching (client-side)
- CDN caching (edge)
- Application-level caching (Redis, Memcached)
- Database query caching
- Object/entity caching

The system must handle cache invalidation across all layers, maintain consistency, support different TTL policies, and handle cache stampede scenarios. Consider both read-heavy and write-heavy scenarios.

### Difficulty Level
**Medium-Difficult**

### Key Architectural Decisions
1. **Cache Hierarchy**: Which layer caches what, cache key strategies
2. **Invalidation Strategy**: TTL vs event-based vs write-through
3. **Consistency Model**: Strong consistency vs eventual consistency
4. **Cache Stampede Prevention**: Locking, probabilistic early expiration
5. **Warming Strategy**: Pre-loading critical data, lazy vs eager loading
6. **Cache-Aside vs Write-Through**: Read and write patterns
7. **Monitoring**: Hit rates, memory usage, eviction policies

### Why This Tests Design Ability
- Tests understanding of caching at different system layers
- Requires knowledge of cache consistency challenges
- Challenges thinking about the cache invalidation problem
- Exposes understanding of performance optimization techniques
- Tests ability to balance complexity with benefits

### Key Concepts Tested
- Multi-layer caching architecture
- Cache invalidation strategies
- Cache consistency patterns
- Cache stampede and thundering herd
- TTL and eviction policies
- Cache-aside and write-through patterns
- CDN and edge caching
- Cache warming and preloading
- Performance monitoring and optimization

---

## Problem 7: API Gateway Design and Implementation

### Problem Statement
Design an API Gateway that serves as the single entry point for a microservices architecture. The gateway should provide:
- Request routing to appropriate backend services
- Authentication and authorization
- Rate limiting and throttling
- Request/response transformation
- Protocol translation (REST to gRPC, etc.)
- Logging, monitoring, and tracing
- API versioning support
- Load balancing and health checking

Design the architecture to handle 100K+ requests per second with minimal latency overhead.

### Difficulty Level
**Medium-Difficult**

### Key Architectural Decisions
1. **Routing Strategy**: Static configuration vs service discovery
2. **Authentication Model**: JWT vs OAuth vs API keys, token validation
3. **Performance Optimization**: Connection pooling, HTTP/2, caching
4. **Resilience**: Timeouts, circuit breakers, retry logic
5. **Scalability**: Stateless design, horizontal scaling
6. **Extensibility**: Plugin architecture for custom logic
7. **Observability**: Distributed tracing, metrics aggregation, logging

### Why This Tests Design Ability
- Tests understanding of reverse proxy patterns
- Requires knowledge of cross-cutting concerns in microservices
- Challenges thinking about performance at scale
- Exposes understanding of security and authentication patterns
- Tests ability to design extensible systems

### Key Concepts Tested
- API Gateway pattern
- Request routing and service discovery
- Authentication and authorization patterns
- Rate limiting and throttling
- Protocol translation and transformation
- Load balancing strategies
- Circuit breaker and timeout management
- Distributed tracing (OpenTelemetry)
- Plugin and middleware architecture
- Performance optimization techniques

---

## Problem 8: Distributed Task Queue and Job Scheduler

### Problem Statement
Design a distributed task queue system (like Celery, Sidekiq, or AWS SQS) that can:
- Accept and queue millions of tasks
- Execute tasks asynchronously across worker nodes
- Support task priorities and scheduling (run at specific time, recurring tasks)
- Handle task failures with retry logic
- Provide visibility into task status and results
- Support different execution guarantees (at-most-once, at-least-once, exactly-once)
- Scale workers up/down based on queue depth

Include design for task persistence, worker coordination, failure handling, and monitoring.

### Difficulty Level
**Difficult**

### Key Architectural Decisions
1. **Queue Implementation**: Message broker selection, partitioning strategy
2. **Task Persistence**: Storage backend, durability guarantees
3. **Worker Coordination**: Leader election, task distribution
4. **Execution Guarantees**: Idempotency, deduplication, acknowledgment patterns
5. **Retry Strategy**: Exponential backoff, dead letter queues, max retries
6. **Scheduling Mechanism**: Delayed tasks, recurring tasks, cron support
7. **Scalability**: Auto-scaling workers, queue partitioning, load balancing
8. **Result Storage**: Where and how to store task results

### Why This Tests Design Ability
- Tests understanding of asynchronous processing patterns
- Requires knowledge of distributed coordination challenges
- Challenges thinking about reliability and fault tolerance
- Exposes understanding of different delivery guarantees
- Tests ability to design for operational observability

### Key Concepts Tested
- Message queue patterns and implementations
- Task scheduling and prioritization
- Distributed worker coordination
- Retry and backoff strategies
- Idempotency and exactly-once processing
- Dead letter queues and error handling
- Auto-scaling and load balancing
- Monitoring and visibility
- Durability and persistence guarantees
- Leader election and consensus

---

## Summary

These 8 problems comprehensively test architectural thinking across multiple dimensions:

**System Design Fundamentals**: Problems 1, 2, 8
**Resilience and Reliability**: Problems 3, 5, 8
**Performance and Scalability**: Problems 1, 3, 6, 7
**Security and Isolation**: Problems 4, 7
**Distributed Systems**: Problems 2, 3, 8
**Design Patterns**: Problems 5, 6, 7

Each problem requires candidates to:
- Make explicit trade-off decisions
- Consider multiple architectural approaches
- Think about failure scenarios
- Balance competing concerns (performance, consistency, cost)
- Demonstrate understanding of real-world constraints

These problems move beyond simple coding exercises to test true architectural maturity and systems thinking.
