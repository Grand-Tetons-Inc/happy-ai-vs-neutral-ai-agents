# THE WORKSET: 15 Medium-to-Difficult Programming Challenges

## Selection Process
Three specialized agents (Algorithm Expert, Architecture Expert, Practical Engineering Expert) each proposed 8 problems. This document contains the final 15 problems selected to provide balanced coverage of:
- **Algorithmic Complexity & Data Structures** (5 problems)
- **System Design & Architecture** (5 problems)
- **Practical Real-World Engineering** (5 problems)

---

## ALGORITHMIC & DATA STRUCTURE PROBLEMS

### Problem 1: LRU Cache Implementation
**Difficulty**: Medium
**Time**: 30-45 minutes

Design and implement an LRU (Least Recently Used) cache supporting O(1) get and put operations. When capacity is reached, evict the least recently used item.

**Key Concepts**: Hash maps, doubly linked lists, O(1) operations, data structure design

---

### Problem 2: Merge K Sorted Lists
**Difficulty**: Medium-Hard
**Time**: 30-45 minutes

Merge K sorted linked lists into one sorted linked list. Optimize for efficiency.

**Key Concepts**: Priority queues, heaps, divide and conquer, complexity analysis

---

### Problem 3: Word Ladder (Shortest Transformation Sequence)
**Difficulty**: Medium-Hard
**Time**: 35-50 minutes

Find shortest transformation from beginWord to endWord, changing one letter at a time, where each intermediate word must exist in the dictionary.

**Key Concepts**: BFS, graph algorithms, state space search, shortest path

---

### Problem 4: Serialize and Deserialize Binary Tree
**Difficulty**: Medium
**Time**: 30-45 minutes

Design an algorithm to serialize a binary tree to a string and deserialize it back to the tree structure.

**Key Concepts**: Tree traversals, encoding/decoding, string parsing, recursion

---

### Problem 5: Longest Increasing Subsequence
**Difficulty**: Medium
**Time**: 30-45 minutes

Find the length of the longest strictly increasing subsequence in an array.

**Key Concepts**: Dynamic programming, binary search optimization, O(n log n) optimization

---

## SYSTEM DESIGN & ARCHITECTURE PROBLEMS

### Problem 6: Design a URL Shortener Service
**Difficulty**: Medium-Difficult
**Time**: 45-60 minutes

Design a URL shortening service handling millions of URLs and billions of redirects per day. Include architecture, database design, caching, and analytics.

**Key Concepts**: Distributed systems, caching, sharding, URL encoding, scalability

---

### Problem 7: Event-Driven Microservices E-Commerce Platform
**Difficulty**: Difficult
**Time**: 60-75 minutes

Design event-driven architecture for e-commerce with Order, Inventory, Payment, Notification, and Shipping services. Handle distributed transactions with eventual consistency.

**Key Concepts**: Event sourcing, saga pattern, message queues, eventual consistency, service boundaries

---

### Problem 8: Distributed Rate Limiter
**Difficulty**: Medium-Difficult
**Time**: 45-60 minutes

Design a distributed rate limiting system supporting multiple strategies (fixed window, sliding window, token bucket) handling millions of requests per second.

**Key Concepts**: Distributed systems, Redis, rate limiting algorithms, consistency trade-offs

---

### Problem 9: Circuit Breaker and Resilience Patterns
**Difficulty**: Medium
**Time**: 40-55 minutes

Implement comprehensive resilience layer with circuit breaker, retry with exponential backoff, bulkhead pattern, timeouts, and fallback mechanisms.

**Key Concepts**: Resilience patterns, failure handling, distributed systems, observability

---

### Problem 10: API Gateway Design and Implementation
**Difficulty**: Medium-Difficult
**Time**: 50-65 minutes

Design API Gateway as single entry point for microservices: routing, auth, rate limiting, protocol translation, monitoring. Handle 100K+ requests/second.

**Key Concepts**: Reverse proxy, authentication, service discovery, load balancing, performance optimization

---

## PRACTICAL REAL-WORLD PROBLEMS

### Problem 11: Log File Analyzer with Streaming and Aggregation
**Difficulty**: Medium-Difficult
**Time**: 45-60 minutes

Build log analyzer processing GB-sized files: parse multiple formats, calculate statistics (p50, p95, p99), filter, output structured results. Stream process without loading into memory.

**Key Concepts**: Stream processing, parsing, percentile algorithms, I/O optimization

---

### Problem 12: Rate-Limited API Client with Retry Logic
**Difficulty**: Medium-Difficult
**Time**: 40-55 minutes

Implement robust HTTP API client: respect rate limits, retry with exponential backoff, handle status codes, thread-safe, timeout handling, metrics tracking.

**Key Concepts**: Concurrency, rate limiting, retry strategies, HTTP protocol, observability

---

### Problem 13: Database Migration Tool
**Difficulty**: Medium-Difficult
**Time**: 45-60 minutes

Create database migration tool: track applied migrations, apply pending migrations in order, support rollback, validate migrations, handle transactions, generate templates.

**Key Concepts**: Database transactions, state management, file operations, SQL, CLI design

---

### Problem 14: Concurrent Web Scraper with Politeness
**Difficulty**: Difficult
**Time**: 60-75 minutes

Build web scraper: crawl from seed URLs, extract via CSS selectors, respect robots.txt, rate limit per domain, worker pool, deduplicate URLs, handle errors, save structured data.

**Key Concepts**: Concurrency, HTTP, HTML parsing, rate limiting, URL normalization, ethics

---

### Problem 15: Task Queue with Priority and Retry
**Difficulty**: Difficult
**Time**: 60-75 minutes

Build task queue system: priority levels, configurable workers, retry with exponential backoff, persist to disk, handle failures, task tracking, scheduled tasks, dead letter queue, metrics.

**Key Concepts**: Priority queues, concurrency, persistence, state machines, distributed systems

---

## Summary Statistics

**Total Problems**: 15
**Difficulty Distribution**:
- Medium: 6 problems
- Medium-Hard/Medium-Difficult: 7 problems
- Difficult: 2 problems

**Estimated Time**:
- Minimum: 30 minutes (shortest problems)
- Maximum: 75 minutes (most complex problems)
- Total for all 15: ~750 minutes (12.5 hours) of focused work

**Concept Coverage**:
- Data Structures: Hash maps, heaps, trees, linked lists, queues, tries
- Algorithms: BFS, DFS, dynamic programming, binary search, sorting, streaming
- System Design: Distributed systems, caching, sharding, event-driven architecture
- Concurrency: Thread safety, worker pools, rate limiting, synchronization
- Real-World Skills: Parsing, I/O optimization, API design, error handling, monitoring

This workset comprehensively tests coding ability, architectural thinking, and practical engineering skills.
