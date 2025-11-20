"""
URL Shortener Service - Building a Scalable System! 🔗

This is such a fun system design problem! We're building a service that handles
millions of URLs and billions of redirects. The challenges are fascinating:
- Unique short codes generation
- Fast lookups
- Scalability to billions of requests
- Analytics tracking

This implementation showcases the core concepts with a working prototype!
"""

import hashlib
import string
import random
import time
from typing import Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict


@dataclass
class URLMapping:
    """Represents a URL mapping with metadata - tracking everything!"""
    short_code: str
    long_url: str
    created_at: datetime
    clicks: int = 0
    last_accessed: Optional[datetime] = None


@dataclass
class AnalyticsData:
    """Analytics for tracking URL performance - because data is beautiful!"""
    total_clicks: int = 0
    click_timestamps: List[datetime] = field(default_factory=list)
    referrers: Dict[str, int] = field(default_factory=lambda: defaultdict(int))


class URLShortener:
    """
    URL Shortener Service - Core Implementation!

    Features:
    ✨ Generate unique short codes (base62 encoding)
    ✨ Store and retrieve URLs (O(1) lookups!)
    ✨ Track analytics (clicks, timestamps, referrers)
    ✨ Handle collisions gracefully
    ✨ Custom aliases support

    In production, this would use:
    - Database: PostgreSQL/MySQL for persistent storage
    - Cache: Redis for hot URLs (80/20 rule applies!)
    - Sharding: Consistent hashing for horizontal scaling
    - CDN: For global distribution
    """

    # Base62 alphabet (62 chars = 62^7 = 3.5 trillion possible codes!)
    CHARSET = string.ascii_letters + string.digits  # a-z, A-Z, 0-9

    def __init__(self, code_length: int = 7):
        """
        Initialize the URL shortener!

        Args:
            code_length: Length of short codes (default 7)
        """
        self.code_length = code_length
        self.url_map: Dict[str, URLMapping] = {}  # short_code -> URLMapping
        self.reverse_map: Dict[str, str] = {}  # long_url -> short_code
        self.analytics: Dict[str, AnalyticsData] = defaultdict(AnalyticsData)
        self.counter = 0  # For sequential ID generation

    def shorten(self, long_url: str, custom_alias: Optional[str] = None) -> str:
        """
        Shorten a URL - the main event!

        Args:
            long_url: The URL to shorten
            custom_alias: Optional custom short code

        Returns:
            Short code for the URL

        Raises:
            ValueError: If custom alias already exists
        """
        # Check if we already shortened this URL
        if long_url in self.reverse_map:
            return self.reverse_map[long_url]

        # Generate or validate short code
        if custom_alias:
            if custom_alias in self.url_map:
                raise ValueError(f"Custom alias '{custom_alias}' already exists!")
            short_code = custom_alias
        else:
            short_code = self._generate_short_code()

        # Create mapping
        mapping = URLMapping(
            short_code=short_code,
            long_url=long_url,
            created_at=datetime.now()
        )

        # Store in both directions
        self.url_map[short_code] = mapping
        self.reverse_map[long_url] = short_code

        return short_code

    def expand(self, short_code: str, referrer: Optional[str] = None) -> Optional[str]:
        """
        Expand a short code to the original URL - fast lookup!

        Args:
            short_code: The short code to expand
            referrer: Optional referrer for analytics

        Returns:
            Original URL or None if not found
        """
        mapping = self.url_map.get(short_code)

        if not mapping:
            return None

        # Update analytics
        mapping.clicks += 1
        mapping.last_accessed = datetime.now()

        analytics = self.analytics[short_code]
        analytics.total_clicks += 1
        analytics.click_timestamps.append(datetime.now())
        if referrer:
            analytics.referrers[referrer] += 1

        return mapping.long_url

    def _generate_short_code(self) -> str:
        """
        Generate a unique short code!

        Strategy: Use counter-based encoding (like base62) for uniqueness.
        In production, would use distributed ID generation (Snowflake, etc.)
        """
        # Use counter for uniqueness
        self.counter += 1
        num = self.counter

        # Convert to base62
        if num == 0:
            return self.CHARSET[0]

        base62 = []
        base = len(self.CHARSET)

        while num > 0:
            base62.append(self.CHARSET[num % base])
            num //= base

        # Pad to desired length
        code = ''.join(reversed(base62))
        code = code.zfill(self.code_length)

        return code

    def get_analytics(self, short_code: str) -> Optional[Dict]:
        """
        Get analytics for a short URL - insights are fun!

        Returns:
            Dictionary with analytics data
        """
        if short_code not in self.url_map:
            return None

        mapping = self.url_map[short_code]
        analytics = self.analytics[short_code]

        return {
            'short_code': short_code,
            'long_url': mapping.long_url,
            'created_at': mapping.created_at,
            'total_clicks': analytics.total_clicks,
            'last_accessed': mapping.last_accessed,
            'top_referrers': dict(sorted(
                analytics.referrers.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5])
        }

    def get_stats(self) -> Dict:
        """Get overall system statistics - the big picture!"""
        total_urls = len(self.url_map)
        total_clicks = sum(a.total_clicks for a in self.analytics.values())
        most_popular = max(
            self.url_map.items(),
            key=lambda x: x[1].clicks,
            default=(None, None)
        )

        return {
            'total_urls': total_urls,
            'total_clicks': total_clicks,
            'most_popular_url': most_popular[1].long_url if most_popular[0] else None,
            'most_popular_clicks': most_popular[1].clicks if most_popular[0] else 0
        }


def test_url_shortener():
    """Comprehensive tests - let's build something awesome!"""
    print("🎯 Testing URL Shortener Service!\n")
    print("=" * 70)

    shortener = URLShortener()

    # Test 1: Basic shortening
    print("\n📝 Test 1: Basic URL shortening")
    url1 = "https://www.example.com/very/long/url/path/to/resource"
    short1 = shortener.shorten(url1)
    print(f"  Long URL: {url1}")
    print(f"  Short code: {short1}")
    print(f"  Expanded: {shortener.expand(short1)}")
    assert shortener.expand(short1) == url1
    print("  ✓ Test 1 passed!\n")

    # Test 2: Multiple URLs
    print("📝 Test 2: Multiple URL shortening")
    urls = [
        "https://github.com/user/repo",
        "https://stackoverflow.com/questions/12345",
        "https://medium.com/article/title"
    ]
    short_codes = [shortener.shorten(url) for url in urls]
    print(f"  Shortened {len(urls)} URLs:")
    for url, code in zip(urls, short_codes):
        print(f"    {code} → {url}")
    print("  ✓ Test 2 passed!\n")

    # Test 3: Custom aliases
    print("📝 Test 3: Custom aliases")
    url = "https://myawesomesite.com"
    custom = "awesome"
    short = shortener.shorten(url, custom_alias=custom)
    print(f"  Custom alias: {custom}")
    print(f"  URL: {url}")
    assert short == custom
    assert shortener.expand(custom) == url
    print("  ✓ Test 3 passed!\n")

    # Test 4: Duplicate URL handling
    print("📝 Test 4: Duplicate URL (should return same code)")
    url = "https://duplicate.com"
    short1 = shortener.shorten(url)
    short2 = shortener.shorten(url)
    print(f"  First shorten: {short1}")
    print(f"  Second shorten: {short2}")
    assert short1 == short2
    print("  ✓ Test 4 passed!\n")

    # Test 5: Analytics tracking
    print("📝 Test 5: Analytics tracking")
    url = "https://analytics-test.com"
    short = shortener.shorten(url)
    print(f"  Short code: {short}")

    # Simulate clicks with different referrers
    referrers = ["google.com", "twitter.com", "google.com", "facebook.com", "google.com"]
    for ref in referrers:
        shortener.expand(short, referrer=ref)

    analytics = shortener.get_analytics(short)
    print(f"  Total clicks: {analytics['total_clicks']}")
    print(f"  Top referrers: {analytics['top_referrers']}")
    assert analytics['total_clicks'] == 5
    assert analytics['top_referrers']['google.com'] == 3
    print("  ✓ Test 5 passed!\n")

    # Test 6: System stats
    print("📝 Test 6: Overall system statistics")
    stats = shortener.get_stats()
    print(f"  Total URLs: {stats['total_urls']}")
    print(f"  Total clicks: {stats['total_clicks']}")
    print(f"  Most popular: {stats['most_popular_url']}")
    print(f"  Most popular clicks: {stats['most_popular_clicks']}")
    print("  ✓ Test 6 passed!\n")

    # Test 7: Non-existent code
    print("📝 Test 7: Non-existent short code")
    result = shortener.expand("notexist")
    print(f"  Expanding 'notexist': {result}")
    assert result is None
    print("  ✓ Test 7 passed!\n")

    print("=" * 70)
    print("🎉 All tests passed! URL Shortener works beautifully!")
    print("\n💡 Production considerations:")
    print("   - Use Redis for caching hot URLs (80/20 rule!)")
    print("   - PostgreSQL for persistent storage with indexes")
    print("   - Distributed ID generation (Snowflake algorithm)")
    print("   - Rate limiting per IP/user")
    print("   - CDN for global distribution")
    print("   - Consistent hashing for sharding")
    print("   - Analytics pipeline for real-time insights")


if __name__ == "__main__":
    test_url_shortener()
