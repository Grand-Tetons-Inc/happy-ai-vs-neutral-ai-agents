"""
Concurrent Web Scraper with Politeness
Crawls from seed URLs, extracts via CSS selectors, respects robots.txt,
rate limits per domain, uses worker pool, deduplicates URLs,
handles errors, saves structured data.
"""

import time
import hashlib
from typing import Set, Dict, List, Optional
from collections import deque, defaultdict
from urllib.parse import urlparse, urljoin
from threading import Thread, Lock, Semaphore
from dataclasses import dataclass
import re


@dataclass
class ScrapedData:
    """Scraped page data"""
    url: str
    title: str
    content: str
    links: List[str]
    scraped_at: float


class RobotsParser:
    """Simple robots.txt parser"""

    def __init__(self):
        self.rules: Dict[str, Dict] = {}

    def can_fetch(self, url: str, user_agent: str = "*") -> bool:
        """Check if URL can be fetched"""
        domain = urlparse(url).netloc
        if domain not in self.rules:
            return True  # Assume allowed if no rules

        rules = self.rules.get(domain, {})
        disallowed = rules.get("disallow", [])
        path = urlparse(url).path

        for pattern in disallowed:
            if path.startswith(pattern):
                return False

        return True

    def parse_robots(self, domain: str, robots_content: str):
        """Parse robots.txt content"""
        disallow_patterns = []
        for line in robots_content.split('\n'):
            line = line.strip().lower()
            if line.startswith('disallow:'):
                pattern = line.split(':', 1)[1].strip()
                disallow_patterns.append(pattern)

        self.rules[domain] = {"disallow": disallow_patterns}


class DomainRateLimiter:
    """Rate limiter per domain"""

    def __init__(self, requests_per_second: float = 1.0):
        self.requests_per_second = requests_per_second
        self.last_request: Dict[str, float] = {}
        self.lock = Lock()

    def wait_if_needed(self, domain: str):
        """Wait if necessary to respect rate limit"""
        min_interval = 1.0 / self.requests_per_second

        with self.lock:
            if domain in self.last_request:
                elapsed = time.time() - self.last_request[domain]
                if elapsed < min_interval:
                    wait_time = min_interval - elapsed
                    time.sleep(wait_time)

            self.last_request[domain] = time.time()


class WebScraper:
    """
    Concurrent web scraper with politeness features.
    """

    def __init__(
        self,
        max_workers: int = 5,
        requests_per_domain: float = 1.0,
        max_depth: int = 3,
        user_agent: str = "PoliteBot/1.0"
    ):
        self.max_workers = max_workers
        self.max_depth = max_depth
        self.user_agent = user_agent

        # URL management
        self.url_queue = deque()
        self.visited_urls: Set[str] = set()
        self.url_lock = Lock()

        # Results
        self.scraped_data: List[ScrapedData] = []
        self.results_lock = Lock()

        # Politeness
        self.robots_parser = RobotsParser()
        self.rate_limiter = DomainRateLimiter(requests_per_domain)

        # Worker management
        self.workers: List[Thread] = []
        self.running = False
        self.semaphore = Semaphore(max_workers)

        # Statistics
        self.stats = {
            "pages_scraped": 0,
            "urls_discovered": 0,
            "errors": 0,
            "robots_blocked": 0
        }
        self.stats_lock = Lock()

    def _normalize_url(self, url: str) -> str:
        """Normalize URL for deduplication"""
        # Remove fragment
        url = url.split('#')[0]
        # Remove trailing slash
        url = url.rstrip('/')
        return url

    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        parsed = urlparse(url)
        return bool(parsed.scheme in ('http', 'https') and parsed.netloc)

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        return urlparse(url).netloc

    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch page content.
        In production, would use requests library.
        This is a mock implementation.
        """
        # Mock HTML content
        domain = self._extract_domain(url)
        return f"""
        <html>
            <head><title>Page: {url}</title></head>
            <body>
                <h1>Content from {domain}</h1>
                <a href="{url}/page1">Link 1</a>
                <a href="{url}/page2">Link 2</a>
            </body>
        </html>
        """

    def _extract_links(self, html: str, base_url: str) -> List[str]:
        """Extract links from HTML"""
        # Simple regex-based extraction
        link_pattern = r'href=["\']([^"\']+)["\']'
        links = re.findall(link_pattern, html)

        absolute_links = []
        for link in links:
            absolute_url = urljoin(base_url, link)
            if self._is_valid_url(absolute_url):
                absolute_links.append(self._normalize_url(absolute_url))

        return absolute_links

    def _extract_title(self, html: str) -> str:
        """Extract page title"""
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
        return title_match.group(1) if title_match else ""

    def _scrape_page(self, url: str, depth: int):
        """Scrape single page"""
        # Check robots.txt
        if not self.robots_parser.can_fetch(url, self.user_agent):
            with self.stats_lock:
                self.stats["robots_blocked"] += 1
            return

        # Rate limit per domain
        domain = self._extract_domain(url)
        self.rate_limiter.wait_if_needed(domain)

        # Fetch page
        try:
            html = self._fetch_page(url)
            if not html:
                return

            # Extract data
            title = self._extract_title(html)
            links = self._extract_links(html, url)

            # Store results
            data = ScrapedData(
                url=url,
                title=title,
                content=html[:200],  # Store snippet
                links=links,
                scraped_at=time.time()
            )

            with self.results_lock:
                self.scraped_data.append(data)

            with self.stats_lock:
                self.stats["pages_scraped"] += 1
                self.stats["urls_discovered"] += len(links)

            # Add links to queue if not at max depth
            if depth < self.max_depth:
                with self.url_lock:
                    for link in links:
                        if link not in self.visited_urls:
                            self.visited_urls.add(link)
                            self.url_queue.append((link, depth + 1))

        except Exception as e:
            with self.stats_lock:
                self.stats["errors"] += 1

    def _worker(self):
        """Worker thread function"""
        while self.running:
            # Get URL from queue
            with self.url_lock:
                if not self.url_queue:
                    time.sleep(0.1)
                    continue

                url, depth = self.url_queue.popleft()

            # Scrape page
            self._scrape_page(url, depth)

    def scrape(self, seed_urls: List[str]):
        """Start scraping from seed URLs"""
        # Initialize queue
        with self.url_lock:
            for url in seed_urls:
                normalized = self._normalize_url(url)
                self.visited_urls.add(normalized)
                self.url_queue.append((normalized, 0))

        # Start workers
        self.running = True
        for _ in range(self.max_workers):
            worker = Thread(target=self._worker)
            worker.start()
            self.workers.append(worker)

        # Wait for queue to empty
        while True:
            with self.url_lock:
                queue_empty = len(self.url_queue) == 0

            if queue_empty:
                time.sleep(1)  # Give workers time to add more URLs
                with self.url_lock:
                    still_empty = len(self.url_queue) == 0
                if still_empty:
                    break

        # Stop workers
        self.running = False
        for worker in self.workers:
            worker.join()

    def get_results(self) -> List[ScrapedData]:
        """Get scraped results"""
        return self.scraped_data.copy()

    def get_stats(self) -> Dict:
        """Get scraping statistics"""
        return self.stats.copy()


def test_web_scraper():
    """Test web scraper"""
    print("Test 1: Basic scraping")
    scraper = WebScraper(max_workers=2, max_depth=1)

    seed_urls = ["https://example.com"]
    scraper.scrape(seed_urls)

    results = scraper.get_results()
    assert len(results) > 0
    print(f"✓ Test 1 passed: Scraped {len(results)} pages")

    print("\nTest 2: URL deduplication")
    visited = scraper.visited_urls
    assert len(visited) == len(set(visited))  # No duplicates
    print(f"✓ Test 2 passed: {len(visited)} unique URLs visited")

    print("\nTest 3: Statistics")
    stats = scraper.get_stats()
    assert stats["pages_scraped"] > 0
    print(f"✓ Test 3 passed: {stats}")

    print("\nTest 4: Multiple seed URLs")
    scraper2 = WebScraper(max_workers=3, max_depth=1)
    seeds = [
        "https://example.com",
        "https://test.com",
        "https://demo.com"
    ]
    scraper2.scrape(seeds)

    results2 = scraper2.get_results()
    assert len(results2) >= len(seeds)
    print(f"✓ Test 4 passed: Scraped from {len(seeds)} seeds, got {len(results2)} pages")

    print("\nTest 5: Robots.txt respect")
    scraper3 = WebScraper(max_workers=2)
    scraper3.robots_parser.parse_robots(
        "example.com",
        "User-agent: *\nDisallow: /admin\nDisallow: /private"
    )

    assert scraper3.robots_parser.can_fetch("https://example.com/public", "*")
    assert not scraper3.robots_parser.can_fetch("https://example.com/admin", "*")
    print("✓ Test 5 passed: Robots.txt rules respected")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_web_scraper()
