"""
URL Shortener Service
Handles millions of URLs and billions of redirects per day
"""

import hashlib
import string
import random
import time
from typing import Optional, Dict
from collections import defaultdict


class URLShortener:
    """
    URL Shortener with base62 encoding and collision handling
    """

    BASE62 = string.ascii_letters + string.digits  # 62 characters

    def __init__(self):
        self.url_to_short = {}  # Cache: long_url -> short_code
        self.short_to_url = {}  # Storage: short_code -> long_url
        self.counter = 0  # Auto-incrementing ID
        self.analytics = defaultdict(int)  # Track click counts

    def _encode_base62(self, num: int) -> str:
        """Convert number to base62 string"""
        if num == 0:
            return self.BASE62[0]

        result = []
        while num > 0:
            result.append(self.BASE62[num % 62])
            num //= 62

        return ''.join(reversed(result))

    def _decode_base62(self, code: str) -> int:
        """Convert base62 string to number"""
        num = 0
        for char in code:
            num = num * 62 + self.BASE62.index(char)
        return num

    def shorten(self, long_url: str) -> str:
        """
        Create short URL from long URL
        Returns existing short code if URL already shortened
        """
        # Check if already shortened
        if long_url in self.url_to_short:
            return self.url_to_short[long_url]

        # Generate short code
        self.counter += 1
        short_code = self._encode_base62(self.counter)

        # Store mapping
        self.short_to_url[short_code] = long_url
        self.url_to_short[long_url] = short_code

        return short_code

    def expand(self, short_code: str) -> Optional[str]:
        """
        Get original URL from short code
        Returns None if not found
        """
        long_url = self.short_to_url.get(short_code)

        # Track analytics
        if long_url:
            self.analytics[short_code] += 1

        return long_url

    def get_stats(self, short_code: str) -> int:
        """Get click count for short URL"""
        return self.analytics.get(short_code, 0)


class DistributedURLShortener:
    """
    Distributed URL Shortener with sharding support
    Simulates distributed system behavior
    """

    def __init__(self, num_shards: int = 4):
        self.num_shards = num_shards
        self.shards = [URLShortener() for _ in range(num_shards)]

    def _get_shard(self, key: str) -> int:
        """Determine shard for a key using consistent hashing"""
        hash_val = int(hashlib.md5(key.encode()).hexdigest(), 16)
        return hash_val % self.num_shards

    def shorten(self, long_url: str) -> str:
        """Shorten URL using appropriate shard"""
        shard_id = self._get_shard(long_url)
        short_code = self.shards[shard_id].shorten(long_url)
        # Prefix with shard ID for routing
        return f"{shard_id}_{short_code}"

    def expand(self, short_code: str) -> Optional[str]:
        """Expand short URL from appropriate shard"""
        try:
            shard_id, code = short_code.split('_', 1)
            shard_id = int(shard_id)
            return self.shards[shard_id].expand(code)
        except (ValueError, IndexError):
            return None

    def get_stats(self, short_code: str) -> int:
        """Get statistics from appropriate shard"""
        try:
            shard_id, code = short_code.split('_', 1)
            shard_id = int(shard_id)
            return self.shards[shard_id].get_stats(code)
        except (ValueError, IndexError):
            return 0


class CustomURLShortener:
    """
    URL Shortener supporting custom aliases
    """

    def __init__(self):
        self.base_shortener = URLShortener()
        self.custom_aliases = {}  # custom_alias -> long_url

    def shorten(self, long_url: str, custom_alias: Optional[str] = None) -> str:
        """
        Shorten URL with optional custom alias
        """
        if custom_alias:
            # Check if custom alias already exists
            if custom_alias in self.custom_aliases:
                if self.custom_aliases[custom_alias] == long_url:
                    return custom_alias
                else:
                    raise ValueError(f"Alias '{custom_alias}' already in use")

            # Use custom alias
            self.custom_aliases[custom_alias] = long_url
            return custom_alias
        else:
            # Use auto-generated code
            return self.base_shortener.shorten(long_url)

    def expand(self, short_code: str) -> Optional[str]:
        """Expand from custom or auto-generated code"""
        # Check custom aliases first
        if short_code in self.custom_aliases:
            return self.custom_aliases[short_code]

        # Fall back to base shortener
        return self.base_shortener.expand(short_code)


def test_url_shortener():
    """Test cases for URL shortener"""
    print("Test 1: Basic shorten and expand")
    shortener = URLShortener()
    short = shortener.shorten("https://www.example.com/very/long/url")
    assert len(short) < 10, "Short code should be concise"
    expanded = shortener.expand(short)
    assert expanded == "https://www.example.com/very/long/url"
    print(f"PASS - Short code: {short}")

    print("\nTest 2: Same URL returns same code")
    short2 = shortener.shorten("https://www.example.com/very/long/url")
    assert short == short2, "Should return same code for same URL"
    print("PASS")

    print("\nTest 3: Analytics tracking")
    shortener.expand(short)
    shortener.expand(short)
    stats = shortener.get_stats(short)
    assert stats == 3, f"Expected 3 clicks, got {stats}"
    print(f"PASS - Click count: {stats}")

    print("\nTest 4: Multiple URLs")
    urls = [
        "https://google.com",
        "https://github.com",
        "https://stackoverflow.com",
    ]
    codes = [shortener.shorten(url) for url in urls]
    assert len(codes) == len(set(codes)), "All codes should be unique"
    for url, code in zip(urls, codes):
        assert shortener.expand(code) == url
    print("PASS")

    print("\nTest 5: Distributed sharding")
    dist_shortener = DistributedURLShortener(num_shards=4)
    urls = [f"https://example{i}.com" for i in range(10)]
    codes = [dist_shortener.shorten(url) for url in urls]

    # Verify all can be expanded
    for url, code in zip(urls, codes):
        assert dist_shortener.expand(code) == url
    print(f"PASS - Distributed across shards")

    print("\nTest 6: Custom aliases")
    custom_shortener = CustomURLShortener()
    code = custom_shortener.shorten("https://mywebsite.com", "my-page")
    assert code == "my-page"
    assert custom_shortener.expand("my-page") == "https://mywebsite.com"
    print("PASS")

    print("\nTest 7: Custom alias collision")
    try:
        custom_shortener.shorten("https://different.com", "my-page")
        assert False, "Should raise error for duplicate alias"
    except ValueError:
        print("PASS - Correctly rejects duplicate alias")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_url_shortener()
