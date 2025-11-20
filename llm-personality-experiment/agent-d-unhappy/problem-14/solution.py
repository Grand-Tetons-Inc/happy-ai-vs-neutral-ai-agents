"""
Concurrent Web Scraper with Politeness
Crawl from seed URLs, respect robots.txt, rate limit per domain,
worker pool, deduplicate URLs, handle errors, save structured data
"""

import time
import threading
from urllib.parse import urlparse, urljoin
from typing import Set, Dict, List, Optional, Callable
from queue import Queue, Empty
from dataclasses import dataclass, field
from collections import defaultdict, deque
import json


@dataclass
class CrawlResult:
    """Result of crawling a URL"""
    url: str
    status_code: int
    title: Optional[str] = None
    links: List[str] = field(default_factory=list)
    data: Dict = field(default_factory=dict)
    error: Optional[str] = None


class RobotsTxtParser:
    """Simple robots.txt parser"""

    def __init__(self):
        self.rules: Dict[str, Dict] = {}

    def parse(self, domain: str, robots_txt: str):
        """Parse robots.txt content for domain"""
        rules = {
            "disallowed": [],
            "crawl_delay": 1.0,
            "user_agent": "*"
        }

        current_ua = None
        for line in robots_txt.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            if ':' not in line:
                continue

            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()

            if key == 'user-agent':
                current_ua = value
            elif key == 'disallow' and current_ua in ['*', 'pythonbot']:
                rules["disallowed"].append(value)
            elif key == 'crawl-delay':
                rules["crawl_delay"] = float(value)

        self.rules[domain] = rules

    def can_fetch(self, domain: str, path: str) -> bool:
        """Check if path can be fetched"""
        if domain not in self.rules:
            return True  # No robots.txt, allow

        for disallowed in self.rules[domain]["disallowed"]:
            if path.startswith(disallowed):
                return False

        return True

    def get_crawl_delay(self, domain: str) -> float:
        """Get crawl delay for domain"""
        if domain not in self.rules:
            return 1.0
        return self.rules[domain].get("crawl_delay", 1.0)


class DomainRateLimiter:
    """Per-domain rate limiting"""

    def __init__(self):
        self.last_access: Dict[str, float] = {}
        self.lock = threading.Lock()

    def wait_if_needed(self, domain: str, min_delay: float):
        """Wait if necessary to respect rate limit for domain"""
        with self.lock:
            now = time.time()
            if domain in self.last_access:
                elapsed = now - self.last_access[domain]
                if elapsed < min_delay:
                    wait_time = min_delay - elapsed
                    time.sleep(wait_time)

            self.last_access[domain] = time.time()


class WebScraper:
    """
    Concurrent web scraper with politeness
    """

    def __init__(
        self,
        num_workers: int = 5,
        max_depth: int = 2,
        respect_robots: bool = True,
        user_agent: str = "PythonBot/1.0"
    ):
        self.num_workers = num_workers
        self.max_depth = max_depth
        self.respect_robots = respect_robots
        self.user_agent = user_agent

        # URL management
        self.url_queue: Queue = Queue()
        self.visited_urls: Set[str] = set()
        self.visited_lock = threading.Lock()

        # Results
        self.results: List[CrawlResult] = []
        self.results_lock = threading.Lock()

        # Politeness
        self.robots_parser = RobotsTxtParser()
        self.rate_limiter = DomainRateLimiter()

        # Worker management
        self.workers: List[threading.Thread] = []
        self.stop_flag = threading.Event()

    def _normalize_url(self, url: str) -> str:
        """Normalize URL for deduplication"""
        # Remove fragment
        if '#' in url:
            url = url.split('#')[0]
        # Remove trailing slash
        if url.endswith('/'):
            url = url[:-1]
        return url

    def _get_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"

    def _fetch_robots_txt(self, domain: str):
        """Fetch and parse robots.txt for domain"""
        robots_url = f"{domain}/robots.txt"

        # Simulate fetching (in production, use requests library)
        # Mock robots.txt content
        robots_txt = """
User-agent: *
Disallow: /admin/
Disallow: /private/
Crawl-delay: 1
"""
        self.robots_parser.parse(domain, robots_txt)

    def _fetch_url(self, url: str) -> CrawlResult:
        """
        Fetch and parse a URL
        In production, would use requests + BeautifulSoup
        """
        parsed = urlparse(url)
        domain = self._get_domain(url)

        # Check robots.txt
        if self.respect_robots:
            if domain not in self.robots_parser.rules:
                self._fetch_robots_txt(domain)

            if not self.robots_parser.can_fetch(domain, parsed.path):
                return CrawlResult(
                    url=url,
                    status_code=403,
                    error="Disallowed by robots.txt"
                )

            # Rate limiting per domain
            delay = self.robots_parser.get_crawl_delay(domain)
            self.rate_limiter.wait_if_needed(domain, delay)

        # Simulate HTTP request
        time.sleep(0.1)  # Simulate network delay

        # Mock response
        status_code = 200
        title = f"Page: {url}"
        links = [
            urljoin(url, "/page1"),
            urljoin(url, "/page2"),
            urljoin(url, "/page3"),
        ]

        return CrawlResult(
            url=url,
            status_code=status_code,
            title=title,
            links=links,
            data={"domain": domain}
        )

    def _worker(self):
        """Worker thread function"""
        while not self.stop_flag.is_set():
            try:
                # Get URL with timeout
                url_info = self.url_queue.get(timeout=1.0)
                url, depth = url_info

                # Check depth limit
                if depth > self.max_depth:
                    self.url_queue.task_done()
                    continue

                # Fetch URL
                try:
                    result = self._fetch_url(url)

                    # Store result
                    with self.results_lock:
                        self.results.append(result)

                    # Add discovered links to queue
                    if result.status_code == 200 and result.links:
                        for link in result.links:
                            normalized = self._normalize_url(link)

                            # Check if already visited
                            with self.visited_lock:
                                if normalized not in self.visited_urls:
                                    self.visited_urls.add(normalized)
                                    self.url_queue.put((normalized, depth + 1))

                except Exception as e:
                    # Record error
                    with self.results_lock:
                        self.results.append(CrawlResult(
                            url=url,
                            status_code=500,
                            error=str(e)
                        ))

                self.url_queue.task_done()

            except Empty:
                continue

    def crawl(self, seed_urls: List[str]) -> List[CrawlResult]:
        """
        Crawl from seed URLs using worker pool
        """
        # Add seed URLs to queue (deduplicate first)
        for url in seed_urls:
            normalized = self._normalize_url(url)
            with self.visited_lock:
                if normalized not in self.visited_urls:
                    self.visited_urls.add(normalized)
                    self.url_queue.put((normalized, 0))

        # Start workers
        for i in range(self.num_workers):
            worker = threading.Thread(target=self._worker, name=f"Worker-{i}")
            worker.start()
            self.workers.append(worker)

        # Wait for queue to be empty
        self.url_queue.join()

        # Stop workers
        self.stop_flag.set()
        for worker in self.workers:
            worker.join()

        return self.results

    def save_results(self, filename: str):
        """Save results to JSON file"""
        data = [
            {
                "url": r.url,
                "status_code": r.status_code,
                "title": r.title,
                "links": r.links,
                "data": r.data,
                "error": r.error
            }
            for r in self.results
        ]

        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)


def test_web_scraper():
    """Test web scraper"""
    print("Testing Concurrent Web Scraper...")
    print("=" * 60)

    # Test 1: Basic crawl
    print("\n--- Test 1: Basic Crawl ---")
    scraper = WebScraper(num_workers=3, max_depth=1)

    seed_urls = [
        "https://example.com/",
        "https://example.com/about"
    ]

    results = scraper.crawl(seed_urls)

    print(f"Crawled {len(results)} pages")
    print(f"Unique URLs visited: {len(scraper.visited_urls)}")

    successful = sum(1 for r in results if r.status_code == 200)
    print(f"Successful: {successful}, Errors: {len(results) - successful}")
    print("✓ Basic crawl works")

    # Test 2: URL deduplication
    print("\n--- Test 2: URL Deduplication ---")
    scraper = WebScraper(num_workers=2, max_depth=0)

    # Add same URL with different formats
    seed_urls = [
        "https://example.com/page",
        "https://example.com/page/",  # Trailing slash
        "https://example.com/page#section",  # Fragment
    ]

    results = scraper.crawl(seed_urls)
    # Should only crawl once due to normalization
    print(f"Crawled {len(results)} unique page(s) from {len(seed_urls)} URLs")
    assert len(results) == 1, "Should deduplicate URLs"
    print("✓ URL deduplication works")

    # Test 3: Depth limiting
    print("\n--- Test 3: Depth Limiting ---")
    scraper = WebScraper(num_workers=2, max_depth=0)
    results = scraper.crawl(["https://example.com/start"])

    # Should only crawl seed URL, not follow links
    print(f"Max depth 0: crawled {len(results)} page(s)")
    assert len(results) == 1, "Should respect depth limit"
    print("✓ Depth limiting works")

    # Test 4: Save results
    print("\n--- Test 4: Save Results ---")
    output_file = "/tmp/crawl_results.json"
    scraper.save_results(output_file)

    with open(output_file, 'r') as f:
        saved_data = json.load(f)

    print(f"Saved {len(saved_data)} results to {output_file}")
    assert len(saved_data) == len(results), "All results should be saved"
    print("✓ Results saved successfully")

    # Test 5: Rate limiting per domain
    print("\n--- Test 5: Rate Limiting ---")
    scraper = WebScraper(num_workers=2, max_depth=0)

    seed_urls = [
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3",
    ]

    start = time.time()
    results = scraper.crawl(seed_urls)
    elapsed = time.time() - start

    # With 1 second crawl delay, should take at least 2 seconds for 3 pages
    print(f"Crawled 3 pages in {elapsed:.2f}s")
    assert elapsed >= 2.0, "Should respect crawl delay"
    print("✓ Rate limiting enforced")

    # Cleanup
    import os
    os.remove(output_file)

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_web_scraper()
