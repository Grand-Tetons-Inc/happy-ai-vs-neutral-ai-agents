# Problem 14: Concurrent Web Scraper with Politeness

## Problem Statement
Build web scraper: crawl from seed URLs, extract via CSS selectors, respect robots.txt, rate limit per domain, worker pool, deduplicate URLs, handle errors, save structured data.

## Key Features
- Concurrent crawling with worker pool
- robots.txt compliance
- Per-domain rate limiting
- URL deduplication
- Depth limiting
- Error handling
- Structured data export

## Implementation provides:
- Thread pool with configurable workers
- robots.txt parsing and enforcement
- Per-domain rate limiting with crawl delays
- URL normalization and deduplication
- Concurrent-safe result collection
- JSON export of crawl results
- Depth-limited crawling

For production use: requests library for HTTP, BeautifulSoup for parsing, proper error handling, more robust robots.txt support, distributed crawling support, and persistent storage.
