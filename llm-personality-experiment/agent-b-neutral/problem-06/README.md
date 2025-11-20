# Problem 6: Design a URL Shortener Service

## Problem Description
Design a URL shortening service handling millions of URLs and billions of redirects per day. Include architecture, database design, caching, and analytics.

## System Design

### Requirements
- Shorten long URLs to short codes
- Redirect short URLs to original URLs
- Track analytics (clicks, timestamps)
- Support custom aliases
- Handle high read/write throughput
- Scale horizontally

### Architecture Components

1. **URL Generation**
   - Base62 encoding for short codes
   - Sequential counter for uniqueness
   - 7-character codes: 62^7 = 3.5 trillion combinations

2. **Storage**
   - Bidirectional mapping (URL ↔ short code)
   - Analytics data per short code
   - Sharding for horizontal scaling

3. **Caching**
   - Cache-aside pattern for reads
   - Reduce database load for hot URLs

4. **Analytics**
   - Click counting
   - Timestamp tracking
   - Creation and access times

## Implementation Details

### Single Instance Shortener
- Hash map for O(1) lookups
- Counter-based ID generation
- Analytics integrated into data structure

### Distributed Shortener
- Consistent hashing for sharding
- Counter ranges prevent collisions across shards
- Distributed cache with shard mapping

### URL Generation Strategies
1. **Counter-based**: Sequential IDs encoded in base62
2. **Hash-based**: MD5 hash of URL (requires collision handling)

## Scalability Considerations

### Database Sharding
- Shard by hash of long URL
- Each shard has unique counter range
- Prevents duplicate short codes

### Caching Strategy
- Cache popular URLs
- Cache stores shard mapping for quick lookups
- Invalidation on delete

### Read/Write Optimization
- Reads >> Writes (typical ratio 100:1)
- Heavy caching for reads
- Async analytics updates possible

## Complexity
- Shorten: O(1)
- Expand: O(1) with cache, O(k) without (k = number of shards)
- Space: O(n) where n = number of URLs

## Production Considerations
- Use distributed database (Cassandra, DynamoDB)
- Redis for caching layer
- Load balancer for request distribution
- CDN for geographic distribution
- Rate limiting per user
- Expiration policies for unused URLs
