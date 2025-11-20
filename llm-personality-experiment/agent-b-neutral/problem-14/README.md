# Problem 14: Concurrent Web Scraper with Politeness

## Problem Description
Build web scraper: crawl from seed URLs, extract via CSS selectors, respect robots.txt, rate limit per domain, worker pool, deduplicate URLs, handle errors, save structured data.

## Features

### 1. Concurrent Crawling
- Worker thread pool
- Parallel page fetching
- Queue-based task distribution

### 2. Politeness
- Robots.txt compliance
- Per-domain rate limiting
- Configurable request delays
- User-agent identification

### 3. URL Management
- Deduplication
- Normalization
- Depth limiting
- Visited tracking

### 4. Data Extraction
- Link extraction
- Title parsing
- Content extraction
- Structured output

### 5. Error Handling
- Exception catching
- Statistics tracking
- Graceful degradation

## Implementation Details

### Worker Pool
- Fixed number of worker threads
- Shared URL queue
- Thread-safe operations

### Rate Limiting
- Per-domain tracking
- Minimum interval enforcement
- Thread-safe access

### URL Normalization
- Remove fragments
- Remove trailing slashes
- Convert to absolute URLs

## Politeness Features

### Robots.txt
- Parse disallow rules
- Check before each request
- User-agent specific

### Rate Limiting
- 1 request per second default
- Configurable per domain
- Prevents server overload

## Complexity
- Time: O(n * d) where n = pages, d = depth
- Space: O(n) for visited URLs and results

## Ethical Considerations
- Respect robots.txt
- Rate limit requests
- Identify bot clearly
- Don't overload servers
