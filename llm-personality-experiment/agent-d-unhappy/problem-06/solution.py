"""
URL Shortener Service
Core implementation with encoding, storage, and analytics
"""

import hashlib
import random
import string
import time
from typing import Dict, Optional, Tuple
from collections import defaultdict
from datetime import datetime


class URLShortener:
    """
    URL Shortener with multiple encoding strategies
    Supports analytics tracking
    """

    def __init__(self, base_url: str = "http://short.url/"):
        self.base_url = base_url
        # Storage: short_code -> (long_url, created_at, expiry)
        self.url_map: Dict[str, Tuple[str, float, Optional[float]]] = {}
        # Reverse lookup: long_url -> short_code (for deduplication)
        self.reverse_map: Dict[str, str] = {}
        # Analytics: short_code -> click_count
        self.analytics: Dict[str, int] = defaultdict(int)
        # Analytics: short_code -> list of access timestamps
        self.access_log: Dict[str, list] = defaultdict(list)

    def _generate_hash_based_code(self, long_url: str, length: int = 7) -> str:
        """Generate short code using hash (deterministic)"""
        hash_obj = hashlib.md5(long_url.encode())
        hash_hex = hash_obj.hexdigest()
        # Convert to base62
        return self._base62_encode(int(hash_hex[:16], 16))[:length]

    def _generate_random_code(self, length: int = 7) -> str:
        """Generate random short code"""
        chars = string.ascii_letters + string.digits
        while True:
            code = ''.join(random.choices(chars, k=length))
            if code not in self.url_map:
                return code

    def _base62_encode(self, num: int) -> str:
        """Encode number to base62 string"""
        if num == 0:
            return '0'
        chars = string.digits + string.ascii_letters
        result = []
        while num > 0:
            result.append(chars[num % 62])
            num //= 62
        return ''.join(reversed(result))

    def _counter_based_encode(self, counter: int) -> str:
        """Encode counter to short code (sequential IDs)"""
        return self._base62_encode(counter)

    def shorten(self, long_url: str, custom_code: Optional[str] = None,
                expiry_seconds: Optional[int] = None,
                strategy: str = "random") -> str:
        """
        Shorten a URL

        Args:
            long_url: The URL to shorten
            custom_code: Optional custom short code
            expiry_seconds: Optional expiry time in seconds
            strategy: Encoding strategy - "random", "hash", or "counter"

        Returns:
            Short URL
        """
        # Check if URL already shortened
        if long_url in self.reverse_map:
            return self.base_url + self.reverse_map[long_url]

        # Generate or use custom code
        if custom_code:
            if custom_code in self.url_map:
                raise ValueError(f"Custom code '{custom_code}' already exists")
            short_code = custom_code
        else:
            if strategy == "hash":
                short_code = self._generate_hash_based_code(long_url)
            elif strategy == "counter":
                short_code = self._counter_based_encode(len(self.url_map) + 1)
            else:  # random
                short_code = self._generate_random_code()

        # Calculate expiry timestamp
        expiry_time = None
        if expiry_seconds:
            expiry_time = time.time() + expiry_seconds

        # Store mapping
        self.url_map[short_code] = (long_url, time.time(), expiry_time)
        self.reverse_map[long_url] = short_code

        return self.base_url + short_code

    def expand(self, short_url: str) -> Optional[str]:
        """
        Expand a short URL to original URL
        Returns None if not found or expired
        Tracks analytics
        """
        # Extract short code
        short_code = short_url.replace(self.base_url, "")

        if short_code not in self.url_map:
            return None

        long_url, created_at, expiry_time = self.url_map[short_code]

        # Check expiry
        if expiry_time and time.time() > expiry_time:
            return None

        # Track analytics
        self.analytics[short_code] += 1
        self.access_log[short_code].append(time.time())

        return long_url

    def get_analytics(self, short_code: str) -> Dict:
        """Get analytics for a short code"""
        if short_code not in self.url_map:
            return {}

        long_url, created_at, expiry_time = self.url_map[short_code]
        clicks = self.analytics[short_code]
        access_times = self.access_log[short_code]

        return {
            "short_code": short_code,
            "long_url": long_url,
            "clicks": clicks,
            "created_at": datetime.fromtimestamp(created_at).isoformat(),
            "expiry_at": datetime.fromtimestamp(expiry_time).isoformat() if expiry_time else None,
            "last_accessed": datetime.fromtimestamp(access_times[-1]).isoformat() if access_times else None,
            "is_expired": expiry_time and time.time() > expiry_time if expiry_time else False
        }

    def delete(self, short_code: str) -> bool:
        """Delete a short URL"""
        if short_code not in self.url_map:
            return False

        long_url, _, _ = self.url_map[short_code]
        del self.url_map[short_code]
        if long_url in self.reverse_map:
            del self.reverse_map[long_url]

        return True


def test_url_shortener():
    """Test URL shortener"""
    print("Testing URL Shortener...")

    shortener = URLShortener()

    # Test 1: Basic shortening
    long_url = "https://www.example.com/very/long/url/path?query=param"
    short_url = shortener.shorten(long_url)
    expanded = shortener.expand(short_url)
    assert expanded == long_url, "Failed: Basic shortening"
    print(f"✓ Test 1 passed: Basic shortening")
    print(f"  {long_url[:50]}... -> {short_url}")

    # Test 2: Custom code
    custom_short = shortener.shorten("https://example.com/custom", custom_code="mycustom")
    assert "mycustom" in custom_short, "Failed: Custom code"
    print("✓ Test 2 passed: Custom code")

    # Test 3: Duplicate custom code should fail
    try:
        shortener.shorten("https://example.com/other", custom_code="mycustom")
        assert False, "Should have raised ValueError"
    except ValueError:
        print("✓ Test 3 passed: Duplicate custom code rejected")

    # Test 4: Deduplication - same URL returns same short code
    url = "https://example.com/dedupe"
    short1 = shortener.shorten(url)
    short2 = shortener.shorten(url)
    assert short1 == short2, "Failed: Deduplication"
    print("✓ Test 4 passed: URL deduplication")

    # Test 5: Analytics
    test_url = "https://example.com/analytics"
    short = shortener.shorten(test_url)
    # Access multiple times
    for _ in range(5):
        shortener.expand(short)
    code = short.replace(shortener.base_url, "")
    analytics = shortener.get_analytics(code)
    assert analytics["clicks"] == 5, f"Failed: Analytics, got {analytics['clicks']} clicks"
    print(f"✓ Test 5 passed: Analytics tracking")
    print(f"  Clicks: {analytics['clicks']}")

    # Test 6: Non-existent URL
    result = shortener.expand("http://short.url/nonexistent")
    assert result is None, "Failed: Non-existent URL"
    print("✓ Test 6 passed: Non-existent URL handling")

    # Test 7: Expiry
    expiring_url = "https://example.com/expiring"
    short_exp = shortener.shorten(expiring_url, expiry_seconds=1)
    expanded_before = shortener.expand(short_exp)
    assert expanded_before == expiring_url, "Failed: Before expiry"
    time.sleep(1.1)
    expanded_after = shortener.expand(short_exp)
    assert expanded_after is None, "Failed: After expiry"
    print("✓ Test 7 passed: URL expiry")

    # Test 8: Different strategies
    url_hash = shortener.shorten("https://example.com/hash", strategy="hash")
    url_counter = shortener.shorten("https://example.com/counter", strategy="counter")
    url_random = shortener.shorten("https://example.com/random", strategy="random")
    assert all([url_hash, url_counter, url_random]), "Failed: Strategies"
    print("✓ Test 8 passed: Multiple encoding strategies")

    # Test 9: Delete
    url_to_delete = "https://example.com/delete"
    short_delete = shortener.shorten(url_to_delete)
    code_delete = short_delete.replace(shortener.base_url, "")
    assert shortener.delete(code_delete), "Failed: Delete"
    assert shortener.expand(short_delete) is None, "Failed: Deleted URL should not expand"
    print("✓ Test 9 passed: URL deletion")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_url_shortener()
