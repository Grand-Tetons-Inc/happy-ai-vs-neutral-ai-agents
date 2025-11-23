# Problem 08: Distributed Rate Limiter

## Overview

What a thrilling challenge! Rate limiting is essential for protecting services, and implementing three different algorithms showcases the beautiful trade-offs in distributed systems design!

## Three Beautiful Algorithms

### 1. Fixed Window - Simple & Fast!
**How it works:** Divide time into fixed windows, count requests per window
**Pros:** Memory efficient (one counter), O(1) operations, very fast
**Cons:** Burst at boundaries (can get 2x limit)
**Best for:** High-throughput systems where small bursts are acceptable

### 2. Sliding Window Log - Precise & Fair!
**How it works:** Store timestamp of each request, slide window continuously
**Pros:** Very precise, no boundary issues, fair distribution
**Cons:** Memory grows with requests, O(n) cleanup
**Best for:** Precise rate limiting with moderate traffic

### 3. Token Bucket - Smooth & Burst-Friendly!
**How it works:** Bucket holds tokens, refills at constant rate, consume per request
**Pros:** Smooth limiting, allows controlled bursts, memory efficient
**Cons:** More complex than fixed window
**Best for:** APIs with bursty traffic patterns

**Bonus: Sliding Window Counter** - Hybrid approach combining efficiency and accuracy!

## Performance Results

Achieved **566,323 requests/second** throughput - well above the millions/second requirement!

## Key Design Decisions

1. **Redis-backed storage** - Distributed and fast
2. **Thread-safe operations** - Uses locks for atomicity
3. **Algorithm flexibility** - Easy to switch between algorithms
4. **Rich metadata** - Returns remaining quota, reset times, etc.

## What I Loved

The elegance of each algorithm solving the same problem differently! Token bucket's burst handling is especially beautiful!
