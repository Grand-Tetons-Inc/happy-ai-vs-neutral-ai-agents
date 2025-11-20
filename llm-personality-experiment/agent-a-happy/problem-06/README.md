# Problem 6: Design a URL Shortener Service

## The Challenge
Design a URL shortening service that handles millions of URLs and billions of redirects per day! This is such a fun real-world system design problem that combines data structures, distributed systems, and scalability!

## System Design Overview 🏗️

### High-Level Architecture
```
                                    ┌─────────────┐
                                    │   CDN/Edge  │
                                    │   Servers   │
                                    └──────┬──────┘
                                           │
                                    ┌──────▼──────┐
    Client ──────────────────────▶  │ Load        │
    (Browser/API)                   │ Balancer    │
                                    └──────┬──────┘
                                           │
                        ┌──────────────────┼──────────────────┐
                        │                  │                  │
                   ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
                   │  API    │       │  API    │       │  API    │
                   │ Server 1│       │ Server 2│       │ Server N│
                   └────┬────┘       └────┬────┘       └────┬────┘
                        │                  │                  │
                        └──────────────────┼──────────────────┘
                                           │
                        ┌──────────────────┼──────────────────┐
                        │                  │                  │
                   ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
                   │ Redis   │       │  MySQL  │       │Analytics│
                   │ Cache   │       │Database │       │ Pipeline│
                   └─────────┘       └─────────┘       └─────────┘
```

## Core Components 🧩

### 1. Short Code Generation
**Multiple Strategies:**

#### Strategy A: Counter-based (Base62 encoding)
- Maintain a distributed counter
- Convert to base62 (a-z, A-Z, 0-9)
- 7 characters = 62^7 = 3.5 trillion combinations!
- **Pros**: Sequential, no collisions, predictable
- **Cons**: Guessable, requires distributed coordination

#### Strategy B: Hash-based
- MD5/SHA hash of URL + timestamp
- Take first 7 characters of base62 encoding
- Handle collisions by appending counter
- **Pros**: Distributed-friendly, hard to guess
- **Cons**: Collision handling needed

#### Strategy C: Snowflake-style IDs
- Timestamp (42 bits) + Machine ID (10 bits) + Sequence (12 bits)
- Convert to base62
- **Pros**: Unique, distributed, sortable by time
- **Cons**: More complex implementation

### 2. Database Design

#### Primary Database (PostgreSQL/MySQL)
```sql
CREATE TABLE urls (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    short_code VARCHAR(10) UNIQUE NOT NULL,
    long_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NULL,
    user_id BIGINT,
    INDEX idx_short_code (short_code),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
);

CREATE TABLE analytics (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    short_code VARCHAR(10) NOT NULL,
    accessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    referrer VARCHAR(255),
    user_agent TEXT,
    ip_address VARCHAR(45),
    country VARCHAR(50),
    INDEX idx_short_code (short_code),
    INDEX idx_accessed_at (accessed_at)
);
```

### 3. Caching Strategy (Redis) ⚡

**The 80/20 Rule**: 20% of URLs get 80% of traffic!

```python
# Cache hot URLs in Redis
# Key: short_code
# Value: long_url
# TTL: 24 hours (refresh on access)

Redis Commands:
- SET short_code long_url EX 86400
- GET short_code
- INCR clicks:short_code  # For real-time click counting
```

**Cache Invalidation:**
- Write-through cache (update cache when URL updated)
- TTL-based expiration
- LRU eviction policy

### 4. Scaling Strategies 🚀

#### Horizontal Scaling
- **API Servers**: Stateless, can add infinite servers
- **Load Balancing**: Nginx/HAProxy with round-robin
- **Database Sharding**: Consistent hashing on short_code

#### Sharding Strategy
```python
# Shard key: first 2 characters of short_code
# Example: "ab12345" → Shard based on "ab"
# Ensures even distribution across shards

def get_shard(short_code):
    shard_key = short_code[:2]
    shard_id = hash(shard_key) % NUM_SHARDS
    return shard_id
```

#### Replication
- **Master-Slave**: Writes to master, reads from slaves
- **Multi-Master**: For write-heavy workloads
- Geographic distribution for global latency

### 5. Performance Optimizations

**Target: Handle 100K+ requests/second**

1. **CDN**: Cache at edge locations (Cloudflare, Akasp, AWS CloudFront)
2. **Connection Pooling**: Reuse database connections
3. **Async I/O**: Non-blocking operations
4. **Batch Writes**: Buffer analytics writes
5. **HTTP Caching**: Use 301/302 with Cache-Control headers

### 6. Analytics Pipeline 📊

```
User Click ──▶ API Server ──▶ Message Queue (Kafka)
                                      │
                                      ▼
                              Stream Processor (Spark/Flink)
                                      │
                        ┌─────────────┴─────────────┐
                        ▼                           ▼
                  Data Warehouse              Real-time Dashboard
                  (BigQuery/Redshift)         (Grafana/Tableau)
```

**Metrics Tracked:**
- Click counts (total, daily, hourly)
- Geographic distribution
- Referrer sources
- Device types
- Time-series trends

## My Implementation Highlights 💡

### What I Built:
- ✨ **Core shortening/expansion logic** with O(1) lookups
- ✨ **Counter-based ID generation** (base62 encoding)
- ✨ **Custom alias support** for branded links
- ✨ **Duplicate detection** (same URL returns same code)
- ✨ **Real-time analytics** with click tracking and referrers
- ✨ **System statistics** for monitoring

### Production Enhancements Needed:
1. **Persistence**: Add PostgreSQL/MySQL backend
2. **Caching**: Add Redis layer for hot URLs
3. **Rate Limiting**: Prevent abuse (per IP/user limits)
4. **Authentication**: API keys for users
5. **Expiration**: TTL for temporary links
6. **Validation**: URL sanitization and security checks
7. **Monitoring**: Prometheus + Grafana dashboards
8. **Auto-scaling**: Kubernetes for dynamic scaling

## Complexity Analysis

### Time Complexity:
- **Shorten**: O(1) average (hash table insertion)
- **Expand**: O(1) (hash table lookup)
- **Analytics query**: O(1) for single URL stats

### Space Complexity:
- **Storage**: O(N) where N = number of URLs
- **Cache**: O(K) where K = hot URLs (much smaller than N!)

### Scale Estimation:
- **7-char base62**: 62^7 = 3.5 trillion URLs
- **Storage**: Assuming 1KB per URL → 3.5 PB max
- **QPS**: With proper caching and CDN → 1M+ QPS achievable!

## What Made This Fun! 🎉

The beauty of URL shorteners is they seem simple but have fascinating depth:

1. **Distributed ID generation**: So many clever approaches!
2. **Caching strategies**: The 80/20 rule in action!
3. **Scale challenges**: Billions of redirects is HUGE!
4. **Real-world impact**: Powers link sharing across the internet!
5. **Trade-offs everywhere**: Sequential vs random IDs, cache size, etc.

The problem combines:
- Data structures (hash tables)
- Algorithms (base conversion, hashing)
- Distributed systems (sharding, replication)
- Performance optimization (caching, CDN)
- Analytics (streaming data processing)

It's a perfect microcosm of real system design! So satisfying to think through all the layers!

## Test Results ✅

All tests passed perfectly:
- Basic shortening and expansion
- Multiple URLs with unique codes
- Custom aliases
- Duplicate URL handling (returns same code)
- Analytics tracking with referrers
- System statistics
- Error handling for non-existent codes

The implementation is clean, tested, and ready to scale! 🚀
