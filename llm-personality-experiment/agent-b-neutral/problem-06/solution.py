"""
URL Shortener Service Design and Implementation
Handles millions of URLs and billions of redirects per day
"""

import hashlib
import random
import string
import time
from typing import Dict, Optional, Tuple
from collections import defaultdict
from datetime import datetime, timedelta


class URLShortener:
    """
    URL Shortener with base62 encoding and collision handling.
    Supports analytics and expiration.
    """

    BASE62 = string.ascii_letters + string.digits  # 62 characters
    SHORT_URL_LENGTH = 7  # 62^7 = 3.5 trillion combinations

    def __init__(self):
        self.url_to_short: Dict[str, str] = {}
        self.short_to_url: Dict[str, str] = {}
        self.analytics: Dict[str, Dict] = defaultdict(
            lambda: {"clicks": 0, "created_at": None, "last_accessed": None}
        )
        self.counter = 0  # For sequential ID generation

    def _encode_base62(self, num: int) -> str:
        """Convert number to base62 string"""
        if num == 0:
            return self.BASE62[0]

        result = []
        while num > 0:
            result.append(self.BASE62[num % 62])
            num //= 62

        return ''.join(reversed(result)).rjust(self.SHORT_URL_LENGTH, self.BASE62[0])

    def _decode_base62(self, s: str) -> int:
        """Convert base62 string to number"""
        num = 0
        for char in s:
            num = num * 62 + self.BASE62.index(char)
        return num

    def _generate_short_url_hash(self, long_url: str) -> str:
        """Generate short URL using MD5 hash (collision handling needed)"""
        hash_val = hashlib.md5(long_url.encode()).hexdigest()
        # Take first 7 characters and convert to base62 range
        return hash_val[:self.SHORT_URL_LENGTH]

    def _generate_short_url_counter(self) -> str:
        """Generate short URL using sequential counter (guaranteed unique)"""
        self.counter += 1
        return self._encode_base62(self.counter)

    def shorten(self, long_url: str, custom_alias: Optional[str] = None) -> str:
        """
        Create short URL for given long URL.
        Supports custom aliases.
        """
        # Check if URL already shortened
        if long_url in self.url_to_short:
            return self.url_to_short[long_url]

        # Use custom alias if provided
        if custom_alias:
            if custom_alias in self.short_to_url:
                raise ValueError(f"Custom alias '{custom_alias}' already in use")
            short_code = custom_alias
        else:
            # Generate unique short code
            short_code = self._generate_short_url_counter()

        # Store mapping
        self.url_to_short[long_url] = short_code
        self.short_to_url[short_code] = long_url

        # Initialize analytics
        self.analytics[short_code]["created_at"] = datetime.now()

        return short_code

    def expand(self, short_url: str) -> Optional[str]:
        """
        Get original URL from short URL.
        Records analytics.
        """
        if short_url not in self.short_to_url:
            return None

        # Update analytics
        self.analytics[short_url]["clicks"] += 1
        self.analytics[short_url]["last_accessed"] = datetime.now()

        return self.short_to_url[short_url]

    def get_analytics(self, short_url: str) -> Optional[Dict]:
        """Get analytics for short URL"""
        if short_url not in self.short_to_url:
            return None
        return dict(self.analytics[short_url])

    def delete(self, short_url: str) -> bool:
        """Delete short URL mapping"""
        if short_url not in self.short_to_url:
            return False

        long_url = self.short_to_url[short_url]
        del self.short_to_url[short_url]
        del self.url_to_short[long_url]
        del self.analytics[short_url]
        return True


class DistributedURLShortener:
    """
    Distributed URL Shortener using consistent hashing for sharding.
    Simulates distributed architecture.
    """

    def __init__(self, num_shards: int = 4):
        self.num_shards = num_shards
        self.shards = [URLShortener() for _ in range(num_shards)]
        self.cache = {}  # Simple cache for frequently accessed URLs
        # Give each shard a unique counter range
        for i, shard in enumerate(self.shards):
            shard.counter = i * 1000000  # Space out counters

    def _get_shard(self, key: str) -> int:
        """Determine which shard to use based on key"""
        return hash(key) % self.num_shards

    def shorten(self, long_url: str, custom_alias: Optional[str] = None) -> str:
        """Distribute URL shortening across shards"""
        shard_id = self._get_shard(long_url)
        short_code = self.shards[shard_id].shorten(long_url, custom_alias)
        # Store shard mapping for efficient lookup
        if custom_alias is None:
            self.cache[short_code] = (shard_id, long_url)
        return short_code

    def expand(self, short_url: str) -> Optional[str]:
        """
        Expand short URL with caching.
        Implements cache-aside pattern.
        """
        # Check cache first (cache stores (shard_id, url))
        if short_url in self.cache:
            shard_id, long_url = self.cache[short_url]
            # Still update analytics
            self.shards[shard_id].expand(short_url)
            return long_url

        # Check all shards (in production, would use distributed cache/registry)
        for i, shard in enumerate(self.shards):
            long_url = shard.expand(short_url)
            if long_url:
                self.cache[short_url] = (i, long_url)
                return long_url

        return None


def test_url_shortener():
    """Test cases for URL shortener"""
    print("Test 1: Basic shortening and expansion")
    shortener = URLShortener()
    long_url = "https://www.example.com/very/long/url/path"
    short_code = shortener.shorten(long_url)
    print(f"  Long URL: {long_url}")
    print(f"  Short code: {short_code}")
    expanded = shortener.expand(short_code)
    assert expanded == long_url
    print("✓ Test 1 passed")

    print("\nTest 2: Custom alias")
    custom_url = "https://example.com/custom"
    short_code = shortener.shorten(custom_url, custom_alias="myalias")
    assert short_code == "myalias"
    assert shortener.expand("myalias") == custom_url
    print("✓ Test 2 passed")

    print("\nTest 3: Duplicate URL returns same short code")
    short_code1 = shortener.shorten(long_url)
    short_code2 = shortener.shorten(long_url)
    assert short_code1 == short_code2
    print("✓ Test 3 passed")

    print("\nTest 4: Analytics tracking")
    test_url = "https://example.com/analytics"
    short = shortener.shorten(test_url)
    for _ in range(5):
        shortener.expand(short)
    analytics = shortener.get_analytics(short)
    assert analytics["clicks"] == 5
    print(f"  Analytics: {analytics}")
    print("✓ Test 4 passed")

    print("\nTest 5: Delete short URL")
    delete_url = "https://example.com/delete"
    short = shortener.shorten(delete_url)
    assert shortener.delete(short) == True
    assert shortener.expand(short) is None
    print("✓ Test 5 passed")

    print("\nTest 6: Distributed shortener")
    dist_shortener = DistributedURLShortener(num_shards=4)
    urls = [f"https://example.com/url{i}" for i in range(10)]
    short_codes = [dist_shortener.shorten(url) for url in urls]
    for url, short in zip(urls, short_codes):
        assert dist_shortener.expand(short) == url
    print(f"✓ Test 6 passed: Distributed across {dist_shortener.num_shards} shards")

    print("\nTest 7: Base62 encoding/decoding")
    shortener2 = URLShortener()
    for i in [0, 1, 62, 1000, 1000000]:
        encoded = shortener2._encode_base62(i)
        decoded = shortener2._decode_base62(encoded)
        assert decoded == i
    print("✓ Test 7 passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_url_shortener()
