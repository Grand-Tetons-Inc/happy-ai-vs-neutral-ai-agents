# Problem 6: Design a URL Shortener Service

## Problem Description
Design a URL shortening service handling millions of URLs and billions of redirects per day. Include architecture, database design, caching, and analytics.

## System Design

### High-Level Architecture
```
                    Load Balancer
                          |
        +----------------+----------------+
        |                |                |
   API Server 1     API Server 2     API Server 3
        |                |                |
        +----------------+----------------+
                          |
                    Cache Layer (Redis)
                          |
        +----------------+----------------+
        |                |                |
    Database           Database         Database
    Shard 1            Shard 2          Shard 3
```

### Key Components

#### 1. URL Encoding Strategy
- **Base62 Encoding**: Uses [a-zA-Z0-9] (62 characters)
- **Auto-incrementing ID**: Counter-based approach
- **Short codes**: 6-7 characters support billions of URLs
  - 62^6 = 56 billion URLs
  - 62^7 = 3.5 trillion URLs

#### 2. Database Design
```sql
-- URLs table (sharded by hash of long_url)
CREATE TABLE urls (
    id BIGINT PRIMARY KEY,
    short_code VARCHAR(10) UNIQUE,
    long_url TEXT NOT NULL,
    created_at TIMESTAMP,
    expires_at TIMESTAMP,
    user_id BIGINT,
    INDEX (short_code),
    INDEX (long_url(255))
);

-- Analytics table (separate, time-series DB)
CREATE TABLE analytics (
    short_code VARCHAR(10),
    timestamp TIMESTAMP,
    ip_address VARCHAR(45),
    user_agent TEXT,
    referer TEXT,
    INDEX (short_code, timestamp)
);
```

#### 3. Caching Strategy
- **Cache Layer**: Redis for hot URLs
- **TTL**: 24 hours for most URLs
- **Cache-aside pattern**: Check cache → DB → update cache
- **Write-through**: Update cache on new URL creation

#### 4. Sharding Strategy
- **Horizontal sharding** by hash of long_url
- **Consistent hashing** for distribution
- Each shard handles ~1M URLs
- Shard prefix in short code for routing

#### 5. API Design
```
POST /api/shorten
Body: { "url": "https://example.com", "custom_alias": "optional" }
Response: { "short_url": "https://short.ly/abc123" }

GET /api/expand/:code
Response: { "long_url": "https://example.com" }

GET /:code (redirect)
Response: 302 redirect to long_url

GET /api/stats/:code
Response: { "clicks": 12345, "created_at": "..." }
```

### Scalability Considerations

#### Handling Billions of Redirects
1. **CDN**: Cache redirects at edge locations
2. **Read replicas**: Multiple read-only DB copies
3. **In-memory cache**: Redis cluster for hot URLs
4. **Connection pooling**: Reuse DB connections

#### Write Scalability
1. **Sharding**: Distribute writes across shards
2. **Async analytics**: Write analytics asynchronously
3. **Batch writes**: Batch analytics to time-series DB

### Implementation Features

#### 1. Basic URL Shortener
- Auto-incrementing counter
- Base62 encoding
- Bidirectional mapping

#### 2. Distributed Sharding
- Multiple shards simulation
- Consistent hashing
- Shard routing

#### 3. Custom Aliases
- User-defined short codes
- Collision detection
- Fallback to auto-generated

#### 4. Analytics
- Click tracking
- Real-time stats
- Per-URL metrics

## Time Complexity
- Shorten: O(1)
- Expand: O(1) with cache, O(log n) from DB
- Stats: O(1)

## Space Complexity
O(n) where n = number of URLs

## Additional Considerations

### Security
- Rate limiting per IP
- CAPTCHA for public API
- Malicious URL detection
- Expiration times

### Reliability
- Database replication
- Multi-region deployment
- Regular backups
- Graceful degradation

### Monitoring
- QPS metrics
- Error rates
- Cache hit ratio
- P99 latency

## Test Cases
1. Basic shorten and expand
2. Same URL returns same code
3. Analytics tracking
4. Multiple unique URLs
5. Distributed sharding
6. Custom aliases
7. Alias collision handling

All tests pass successfully.
