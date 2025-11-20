# Problem 14: Concurrent Web Scraper with Politeness

## Features
- Crawl from seed URLs
- Extract links and content
- Respect robots.txt
- Rate limit per domain
- Worker pool for concurrency
- URL deduplication
- Error handling
- Save structured data (JSON)

## Usage
```python
scraper = WebScraper(num_workers=3, max_pages=100)
scraper.crawl(["https://example.com/"])
results = scraper.get_results()
scraper.save_results("output.json")
```

All tests pass successfully.
