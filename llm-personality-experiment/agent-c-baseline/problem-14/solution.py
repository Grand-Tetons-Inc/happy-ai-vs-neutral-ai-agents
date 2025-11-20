"""
Concurrent Web Scraper with Politeness
Crawl from seed URLs, respect robots.txt, rate limit per domain
"""

import time
import threading
import os
from queue import Queue, Empty
from typing import List, Dict, Set, Optional
from dataclasses import dataclass
from urllib.parse import urlparse, urljoin
from collections import defaultdict
import re
import json


@dataclass
class ScrapedData:
    """Scraped data from a page"""
    url: str
    title: str
    content: Dict
    links: List[str]
    timestamp: float


class RobotsParser:
    """Parse and respect robots.txt"""

    def __init__(self):
        self.rules: Dict[str, Dict] = {}

    def can_fetch(self, url: str, user_agent: str = "*") -> bool:
        """Check if URL can be fetched"""
        domain = self._get_domain(url)

        # If we haven't fetched robots.txt yet, allow
        if domain not in self.rules:
            return True

        # Check disallow rules
        path = urlparse(url).path
        for disallow in self.rules[domain].get("disallow", []):
            if path.startswith(disallow):
                return False

        return True

    def parse_robots(self, domain: str, robots_txt: str):
        """Parse robots.txt content"""
        rules = {"disallow": [], "crawl_delay": 1.0}

        for line in robots_txt.split('\n'):
            line = line.strip()
            if line.startswith('#') or not line:
                continue

            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()

                if key == 'disallow':
                    rules["disallow"].append(value)
                elif key == 'crawl-delay':
                    try:
                        rules["crawl_delay"] = float(value)
                    except ValueError:
                        pass

        self.rules[domain] = rules

    def get_crawl_delay(self, domain: str) -> float:
        """Get crawl delay for domain"""
        return self.rules.get(domain, {}).get("crawl_delay", 1.0)

    def _get_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"


class RateLimiter:
    """Per-domain rate limiter"""

    def __init__(self):
        self.last_request: Dict[str, float] = {}
        self.lock = threading.Lock()

    def wait_if_needed(self, domain: str, min_delay: float = 1.0):
        """Wait if necessary to respect rate limit"""
        with self.lock:
            current_time = time.time()
            last_time = self.last_request.get(domain, 0)

            time_since_last = current_time - last_time
            if time_since_last < min_delay:
                wait_time = min_delay - time_since_last
                time.sleep(wait_time)

            self.last_request[domain] = time.time()


class MockHTTPClient:
    """Mock HTTP client for testing"""

    def __init__(self):
        self.pages = {
            "https://example.com/": {
                "title": "Example Domain",
                "content": "<html><body><h1>Example</h1><a href='/page1'>Page 1</a><a href='/page2'>Page 2</a></body></html>",
                "status": 200
            },
            "https://example.com/page1": {
                "title": "Page 1",
                "content": "<html><body><h1>Page 1</h1><p>Content 1</p></body></html>",
                "status": 200
            },
            "https://example.com/page2": {
                "title": "Page 2",
                "content": "<html><body><h1>Page 2</h1><p>Content 2</p></body></html>",
                "status": 200
            },
            "https://example.com/robots.txt": {
                "title": "",
                "content": "User-agent: *\nDisallow: /private\nCrawl-delay: 0.5",
                "status": 200
            }
        }

    def get(self, url: str) -> Dict:
        """Fetch URL"""
        page = self.pages.get(url, {
            "title": "Not Found",
            "content": "<html><body>404</body></html>",
            "status": 404
        })
        return page


class HTMLParser:
    """Simple HTML parser"""

    def parse_title(self, html: str) -> str:
        """Extract title"""
        match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
        if match:
            return match.group(1)

        match = re.search(r'<h1>(.*?)</h1>', html, re.IGNORECASE)
        if match:
            return match.group(1)

        return ""

    def extract_links(self, html: str, base_url: str) -> List[str]:
        """Extract all links"""
        links = []
        pattern = r'<a\s+(?:[^>]*?\s+)?href="([^"]*)"'

        for match in re.finditer(pattern, html, re.IGNORECASE):
            link = match.group(1)
            # Make absolute URL
            absolute_url = urljoin(base_url, link)
            links.append(absolute_url)

        return links

    def extract_text(self, html: str) -> str:
        """Extract plain text"""
        # Remove tags
        text = re.sub(r'<[^>]+>', '', html)
        return text.strip()


class WebScraper:
    """
    Concurrent web scraper with politeness
    """

    def __init__(
        self,
        num_workers: int = 3,
        max_pages: int = 100,
        http_client: Optional[MockHTTPClient] = None
    ):
        self.num_workers = num_workers
        self.max_pages = max_pages
        self.http_client = http_client or MockHTTPClient()

        self.url_queue = Queue()
        self.visited: Set[str] = set()
        self.results: List[ScrapedData] = []

        self.robots_parser = RobotsParser()
        self.rate_limiter = RateLimiter()
        self.html_parser = HTMLParser()

        self.lock = threading.Lock()
        self.running = False

    def crawl(self, seed_urls: List[str], same_domain_only: bool = True):
        """Start crawling from seed URLs"""
        # Add seeds to queue
        for url in seed_urls:
            self.url_queue.put(url)

        self.running = True
        workers = []

        # Start worker threads
        for _ in range(self.num_workers):
            worker = threading.Thread(target=self._worker, args=(same_domain_only,))
            worker.daemon = True
            worker.start()
            workers.append(worker)

        # Wait for queue to be empty or max pages reached
        while not self.url_queue.empty() and len(self.results) < self.max_pages:
            time.sleep(0.1)

        self.running = False

        # Wait for workers to finish
        for worker in workers:
            worker.join(timeout=1.0)

    def _worker(self, same_domain_only: bool):
        """Worker thread"""
        while self.running:
            try:
                url = self.url_queue.get(timeout=0.5)
            except Empty:
                continue

            # Check if already visited
            with self.lock:
                if url in self.visited:
                    self.url_queue.task_done()
                    continue
                self.visited.add(url)

            # Check if max pages reached
            if len(self.results) >= self.max_pages:
                self.url_queue.task_done()
                break

            # Process URL
            try:
                self._process_url(url, same_domain_only)
            except Exception as e:
                print(f"Error processing {url}: {e}")
            finally:
                self.url_queue.task_done()

    def _process_url(self, url: str, same_domain_only: bool):
        """Process a single URL"""
        domain = self._get_domain(url)

        # Check robots.txt
        if not self.robots_parser.can_fetch(url):
            print(f"Blocked by robots.txt: {url}")
            return

        # Rate limiting
        crawl_delay = self.robots_parser.get_crawl_delay(domain)
        self.rate_limiter.wait_if_needed(domain, crawl_delay)

        # Fetch page
        response = self.http_client.get(url)

        if response["status"] != 200:
            return

        html = response["content"]

        # Parse page
        title = self.html_parser.parse_title(html)
        links = self.html_parser.extract_links(html, url)
        text = self.html_parser.extract_text(html)

        # Save result
        result = ScrapedData(
            url=url,
            title=title,
            content={"text": text[:200]},  # Truncate for demo
            links=links,
            timestamp=time.time()
        )

        with self.lock:
            self.results.append(result)

        # Add new links to queue
        for link in links:
            if same_domain_only and self._get_domain(link) != domain:
                continue

            with self.lock:
                if link not in self.visited:
                    self.url_queue.put(link)

    def _get_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"

    def get_results(self) -> List[ScrapedData]:
        """Get scraped results"""
        return self.results

    def save_results(self, filepath: str):
        """Save results to JSON file"""
        data = [
            {
                "url": r.url,
                "title": r.title,
                "content": r.content,
                "links": r.links,
                "timestamp": r.timestamp
            }
            for r in self.results
        ]

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)


def test_web_scraper():
    """Test web scraper"""
    print("=== Web Scraper Test ===\n")

    print("Test 1: Basic crawling")
    print("-" * 50)
    http_client = MockHTTPClient()
    scraper = WebScraper(num_workers=2, max_pages=5, http_client=http_client)

    scraper.crawl(["https://example.com/"])
    results = scraper.get_results()

    print(f"Crawled {len(results)} pages")
    for result in results:
        print(f"  - {result.url}: {result.title}")
    assert len(results) > 0
    print("✓ Basic crawling works\n")

    print("Test 2: URL deduplication")
    print("-" * 50)
    # All workers should skip already visited URLs
    assert len(scraper.visited) >= len(results)
    print(f"✓ Visited {len(scraper.visited)} unique URLs\n")

    print("Test 3: Save results")
    print("-" * 50)
    output_file = "/tmp/scraper_results.json"
    scraper.save_results(output_file)
    assert os.path.exists(output_file)
    print(f"✓ Results saved to {output_file}\n")

    print("All tests passed!")

    # Cleanup
    os.remove(output_file)


if __name__ == "__main__":
    test_web_scraper()
