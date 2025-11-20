# Problem 6: Design a URL Shortener Service

## System Requirements
- Handle millions of URLs
- Billions of redirects per day
- Low latency reads
- Analytics tracking
- Custom short URLs
- URL expiration

## High-Level Architecture

### Components

1. **API Layer**
   - REST endpoints: POST /shorten, GET /{shortCode}
   - Rate limiting
   - Authentication for custom URLs

2. **Application Layer**
   - URL encoding/decoding logic
   - Business logic
   - Analytics processing

3. **Data Layer**
   - Primary DB: URL mappings
   - Cache: Redis for hot URLs
   - Analytics DB: Time-series for metrics

4. **CDN/Load Balancer**
   - Distribute traffic
   - Geographic routing
   - DDoS protection

## Encoding Strategies

### 1. Hash-Based (MD5/SHA)
- **Pros**: Deterministic, same URL -> same hash
- **Cons**: Collision handling needed, not sequential
- **Use case**: Deduplication important

### 2. Counter-Based (Base62 encoding)
- **Pros**: Sequential, predictable length, collision-free
- **Cons**: Predictable, requires distributed counter
- **Use case**: High volume, need uniqueness guarantee

### 3. Random Generation
- **Pros**: Unpredictable, easy to implement
- **Cons**: Need collision checking, small collision risk
- **Use case**: Security, prevent enumeration

## Implementation Approach

### URL Encoding
- Base62 encoding (a-z, A-Z, 0-9) = 62 characters
- 7 characters = 62^7 = 3.5 trillion combinations
- Sufficient for billions of URLs with margin

### Data Model
```
url_mappings:
  - short_code (PK, indexed)
  - long_url
  - created_at
  - expiry_at
  - user_id

analytics:
  - short_code (FK)
  - timestamp
  - user_agent
  - geo_location
  - referrer
```

### Caching Strategy
- **Redis Layer**: Cache hot URLs (80/20 rule)
- **TTL**: 24 hours for normal URLs
- **Write-through**: Update cache on new URLs
- **Cache invalidation**: On expiry or delete

### Sharding Strategy
- **Range-based**: Shard by first character of short code
- **Hash-based**: Hash short code to determine shard
- **Geographic**: Shard by user location for latency

## Scalability Considerations

### Read Optimization
- Heavy read workload (billions of redirects)
- Multi-layer caching: CDN -> Redis -> DB
- Read replicas for database
- Eventual consistency acceptable for analytics

### Write Optimization
- Batch writes for analytics
- Async processing for non-critical operations
- Write to message queue, process later

### Capacity Planning
- 1M new URLs per day
- 100:1 read/write ratio
- 7-character codes = 3.5T capacity
- Years of runway before exhaustion

## Distributed ID Generation

### Options:
1. **Centralized Counter** (with caching)
   - Pre-allocate ranges to each server
   - Each server generates IDs from its range

2. **Twitter Snowflake**
   - Timestamp + Worker ID + Sequence
   - 64-bit IDs, no coordination needed

3. **UUID**
   - No coordination, but longer codes

## Analytics Implementation
- Async event processing
- Batch writes to analytics DB
- Pre-aggregation for dashboards
- Separate read path for analytics queries

## Availability & Reliability
- **Multi-region deployment**: 99.99% uptime
- **Health checks**: Monitor service health
- **Graceful degradation**: Serve from cache if DB down
- **Circuit breaker**: Prevent cascade failures

## Security Considerations
- **Rate limiting**: Prevent abuse
- **Blacklist**: Block malicious URLs
- **Custom URL validation**: Prevent profanity, collisions
- **HTTPS**: Secure redirects
- **DoS protection**: CDN-level filtering

## Monitoring & Observability
- **Metrics**: Latency, error rate, throughput
- **Alerts**: SLA violations, error spikes
- **Logging**: Structured logs for debugging
- **Tracing**: Distributed tracing for requests

## Implementation Notes
The provided solution implements:
- Core URL shortening logic
- Multiple encoding strategies
- Analytics tracking
- Custom codes
- URL expiration
- Deduplication

For production:
- Add persistent storage (PostgreSQL/MySQL)
- Implement Redis caching layer
- Add rate limiting
- Implement proper authentication
- Add comprehensive monitoring
- Deploy across multiple regions
