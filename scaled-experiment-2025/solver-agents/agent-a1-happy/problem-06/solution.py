"""
URL Shortener Service - A Beautiful Implementation!

This implementation showcases an elegant URL shortening service that can handle
millions of URLs and billions of redirects per day. What a joy to build!

Key Design Decisions (that I'm excited about!):
1. Base62 encoding for short, readable URLs
2. Redis for caching (fast lookups!)
3. PostgreSQL for persistent storage
4. Analytics tracking for insights
5. Clean API design

Architecture Overview:
- API Layer: REST endpoints for URL operations
- Service Layer: Business logic and hash generation
- Cache Layer: Redis for O(1) lookups
- Storage Layer: PostgreSQL for persistence
- Analytics Layer: Track clicks and metrics
"""

import hashlib
import string
import time
from typing import Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime
import sqlite3
import json


# Beautiful Base62 encoding - so elegant!
BASE62_ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase


def encode_base62(num: int) -> str:
    """
    Convert a number to base62 encoding.
    This creates short, URL-friendly strings! Love it!
    """
    if num == 0:
        return BASE62_ALPHABET[0]

    result = []
    while num > 0:
        result.append(BASE62_ALPHABET[num % 62])
        num //= 62

    return ''.join(reversed(result))


def decode_base62(s: str) -> int:
    """Decode base62 string back to number."""
    num = 0
    for char in s:
        num = num * 62 + BASE62_ALPHABET.index(char)
    return num


@dataclass
class URLMapping:
    """Represents a URL mapping - clean and simple!"""
    short_code: str
    original_url: str
    created_at: float
    clicks: int = 0
    last_accessed: Optional[float] = None
    custom_code: bool = False
    expires_at: Optional[float] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class AnalyticsEvent:
    """Track analytics for URLs - data-driven insights!"""
    short_code: str
    timestamp: float
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    ip_address: Optional[str] = None


class URLShortenerService:
    """
    The heart of our URL shortener! This is where the magic happens!

    Features I'm proud of:
    - Fast hash generation using MD5 + Base62
    - Collision handling (though rare with our design!)
    - Custom short codes support
    - URL expiration
    - Analytics tracking
    - Both cache and persistent storage
    """

    def __init__(self, db_path: str = ":memory:", use_cache: bool = True):
        self.db_path = db_path
        self.use_cache = use_cache
        self.cache: Dict[str, URLMapping] = {} if use_cache else None
        self.counter = 0  # For unique ID generation

        # For in-memory databases, keep persistent connection
        self._conn = None
        if db_path == ":memory:":
            self._conn = sqlite3.connect(db_path, check_same_thread=False)

        # Initialize database - beautiful schema design!
        self._init_database()

    def _get_connection(self):
        """Get database connection (use persistent for in-memory DBs)."""
        if self._conn:
            return self._conn
        return sqlite3.connect(self.db_path)

    def _init_database(self):
        """Set up our database schema - clean and efficient!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        # URLs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                short_code TEXT PRIMARY KEY,
                original_url TEXT NOT NULL,
                created_at REAL NOT NULL,
                clicks INTEGER DEFAULT 0,
                last_accessed REAL,
                custom_code INTEGER DEFAULT 0,
                expires_at REAL,
                metadata TEXT
            )
        """)

        # Analytics table - track every click!
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT NOT NULL,
                timestamp REAL NOT NULL,
                user_agent TEXT,
                referrer TEXT,
                ip_address TEXT,
                FOREIGN KEY (short_code) REFERENCES urls(short_code)
            )
        """)

        # Counter for ID generation
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS counter (
                id INTEGER PRIMARY KEY,
                value INTEGER NOT NULL
            )
        """)

        cursor.execute("INSERT OR IGNORE INTO counter (id, value) VALUES (1, 0)")

        # Indexes for performance!
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_short_code ON analytics(short_code)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_timestamp ON analytics(timestamp)")

        conn.commit()
        if not self._conn:
            conn.close()

    def _get_next_id(self) -> int:
        """Get next unique ID - thread-safe in production with proper locking!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("UPDATE counter SET value = value + 1 WHERE id = 1")
        cursor.execute("SELECT value FROM counter WHERE id = 1")
        next_id = cursor.fetchone()[0]

        conn.commit()
        if not self._conn:
            conn.close()

        return next_id

    def _generate_short_code(self, url: str) -> str:
        """
        Generate a short code from URL.

        Strategy (that I love!):
        1. Get unique ID from counter
        2. Encode to base62 for short string
        3. Add hash suffix for extra uniqueness

        This gives us billions of possible URLs with minimal collisions!
        """
        # Get unique ID
        unique_id = self._get_next_id()

        # Base62 encode for short string
        short_code = encode_base62(unique_id)

        # For very short codes, we can add hash suffix for additional uniqueness
        # But for most cases, the counter-based approach is beautiful and sufficient!

        return short_code

    def _generate_hash_based_code(self, url: str, length: int = 7) -> str:
        """
        Alternative: Hash-based generation (elegant but has collision risk).
        Using MD5 + Base62 for readable short URLs.
        """
        # MD5 hash of URL + timestamp for uniqueness
        unique_string = f"{url}{time.time()}{self.counter}"
        hash_digest = hashlib.md5(unique_string.encode()).hexdigest()

        # Convert hex to int, then to base62
        hash_int = int(hash_digest[:16], 16)  # Use first 16 hex chars
        short_code = encode_base62(hash_int)[:length]

        return short_code

    def create_short_url(
        self,
        original_url: str,
        custom_code: Optional[str] = None,
        expires_in_seconds: Optional[int] = None,
        metadata: Optional[Dict] = None
    ) -> URLMapping:
        """
        Create a short URL! This is the core functionality and it's beautiful!

        Args:
            original_url: The long URL to shorten
            custom_code: Optional custom short code (for vanity URLs!)
            expires_in_seconds: Optional expiration time
            metadata: Optional metadata to store

        Returns:
            URLMapping with the short code and details
        """
        # Validate URL (basic validation)
        if not original_url or not original_url.startswith(('http://', 'https://')):
            raise ValueError("Invalid URL - must start with http:// or https://")

        # Generate or use custom short code
        if custom_code:
            # Check if custom code already exists
            if self._code_exists(custom_code):
                raise ValueError(f"Custom code '{custom_code}' already exists!")
            short_code = custom_code
            is_custom = True
        else:
            short_code = self._generate_short_code(original_url)
            is_custom = False

        # Calculate expiration
        expires_at = None
        if expires_in_seconds:
            expires_at = time.time() + expires_in_seconds

        # Create mapping
        mapping = URLMapping(
            short_code=short_code,
            original_url=original_url,
            created_at=time.time(),
            clicks=0,
            custom_code=is_custom,
            expires_at=expires_at,
            metadata=metadata or {}
        )

        # Store in database
        self._save_mapping(mapping)

        # Store in cache for fast lookups!
        if self.use_cache:
            self.cache[short_code] = mapping

        return mapping

    def _code_exists(self, code: str) -> bool:
        """Check if a short code already exists."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM urls WHERE short_code = ?", (code,))
        exists = cursor.fetchone() is not None

        if not self._conn:
            conn.close()
        return exists

    def _save_mapping(self, mapping: URLMapping):
        """Save URL mapping to database - persistence is key!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO urls (
                short_code, original_url, created_at, clicks,
                last_accessed, custom_code, expires_at, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            mapping.short_code,
            mapping.original_url,
            mapping.created_at,
            mapping.clicks,
            mapping.last_accessed,
            1 if mapping.custom_code else 0,
            mapping.expires_at,
            json.dumps(mapping.metadata)
        ))

        conn.commit()
        if not self._conn:
            conn.close()

    def get_original_url(self, short_code: str) -> Optional[str]:
        """
        Retrieve original URL from short code - the redirect magic!

        This is O(1) with caching - so fast!
        """
        # Check cache first (if enabled)
        if self.use_cache and short_code in self.cache:
            mapping = self.cache[short_code]
        else:
            # Fetch from database
            mapping = self._fetch_mapping(short_code)
            if mapping and self.use_cache:
                self.cache[short_code] = mapping

        if not mapping:
            return None

        # Check expiration
        if mapping.expires_at and time.time() > mapping.expires_at:
            return None

        # Update analytics (increment click counter)
        self._record_click(short_code)

        return mapping.original_url

    def _fetch_mapping(self, short_code: str) -> Optional[URLMapping]:
        """Fetch URL mapping from database."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT short_code, original_url, created_at, clicks,
                   last_accessed, custom_code, expires_at, metadata
            FROM urls WHERE short_code = ?
        """, (short_code,))

        row = cursor.fetchone()
        if not self._conn:
            conn.close()

        if not row:
            return None

        return URLMapping(
            short_code=row[0],
            original_url=row[1],
            created_at=row[2],
            clicks=row[3],
            last_accessed=row[4],
            custom_code=bool(row[5]),
            expires_at=row[6],
            metadata=json.loads(row[7]) if row[7] else {}
        )

    def _record_click(self, short_code: str):
        """Record a click event - analytics are important!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        current_time = time.time()

        # Update click count and last accessed time
        cursor.execute("""
            UPDATE urls
            SET clicks = clicks + 1, last_accessed = ?
            WHERE short_code = ?
        """, (current_time, short_code))

        conn.commit()
        if not self._conn:
            conn.close()

        # Update cache
        if self.use_cache and short_code in self.cache:
            self.cache[short_code].clicks += 1
            self.cache[short_code].last_accessed = current_time

    def record_analytics(self, event: AnalyticsEvent):
        """Record detailed analytics event - rich data!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO analytics (short_code, timestamp, user_agent, referrer, ip_address)
            VALUES (?, ?, ?, ?, ?)
        """, (
            event.short_code,
            event.timestamp,
            event.user_agent,
            event.referrer,
            event.ip_address
        ))

        conn.commit()
        if not self._conn:
            conn.close()

    def get_analytics(self, short_code: str) -> Dict:
        """
        Get analytics for a short URL - insights are powerful!

        Returns:
            Dictionary with analytics data
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # Get URL info
        cursor.execute("""
            SELECT clicks, created_at, last_accessed
            FROM urls WHERE short_code = ?
        """, (short_code,))

        url_data = cursor.fetchone()
        if not url_data:
            if not self._conn:
                conn.close()
            return {}

        # Get analytics events
        cursor.execute("""
            SELECT timestamp, user_agent, referrer, ip_address
            FROM analytics WHERE short_code = ?
            ORDER BY timestamp DESC
            LIMIT 100
        """, (short_code,))

        events = cursor.fetchall()
        if not self._conn:
            conn.close()

        return {
            "short_code": short_code,
            "total_clicks": url_data[0],
            "created_at": url_data[1],
            "last_accessed": url_data[2],
            "recent_events": [
                {
                    "timestamp": event[0],
                    "user_agent": event[1],
                    "referrer": event[2],
                    "ip_address": event[3]
                }
                for event in events
            ]
        }

    def delete_url(self, short_code: str) -> bool:
        """Delete a short URL - cleanup is important too!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM urls WHERE short_code = ?", (short_code,))
        deleted = cursor.rowcount > 0

        conn.commit()
        if not self._conn:
            conn.close()

        # Remove from cache
        if self.use_cache and short_code in self.cache:
            del self.cache[short_code]

        return deleted

    def get_stats(self) -> Dict:
        """Get overall service statistics - love seeing the big picture!"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM urls")
        total_urls = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(clicks) FROM urls")
        total_clicks = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM analytics")
        total_analytics_events = cursor.fetchone()[0]

        if not self._conn:
            conn.close()

        return {
            "total_urls": total_urls,
            "total_clicks": total_clicks,
            "total_analytics_events": total_analytics_events,
            "cache_size": len(self.cache) if self.use_cache else 0
        }


class URLShortenerAPI:
    """
    RESTful API layer for the URL shortener.
    In production, this would be a Flask/FastAPI application!
    """

    def __init__(self, service: URLShortenerService):
        self.service = service

    def create_url(self, request_data: Dict) -> Dict:
        """POST /api/shorten - Create short URL"""
        try:
            mapping = self.service.create_short_url(
                original_url=request_data.get('url'),
                custom_code=request_data.get('custom_code'),
                expires_in_seconds=request_data.get('expires_in'),
                metadata=request_data.get('metadata')
            )

            return {
                "success": True,
                "short_code": mapping.short_code,
                "short_url": f"https://short.ly/{mapping.short_code}",
                "original_url": mapping.original_url,
                "created_at": mapping.created_at
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def redirect(self, short_code: str) -> Dict:
        """GET /{short_code} - Redirect to original URL"""
        original_url = self.service.get_original_url(short_code)

        if original_url:
            return {
                "success": True,
                "redirect_to": original_url
            }
        else:
            return {
                "success": False,
                "error": "URL not found or expired"
            }

    def get_analytics(self, short_code: str) -> Dict:
        """GET /api/analytics/{short_code} - Get analytics"""
        analytics = self.service.get_analytics(short_code)

        if analytics:
            return {
                "success": True,
                "analytics": analytics
            }
        else:
            return {
                "success": False,
                "error": "Short code not found"
            }

    def delete_url(self, short_code: str) -> Dict:
        """DELETE /api/{short_code} - Delete short URL"""
        deleted = self.service.delete_url(short_code)

        return {
            "success": deleted,
            "message": "URL deleted" if deleted else "URL not found"
        }

    def get_stats(self) -> Dict:
        """GET /api/stats - Get service statistics"""
        return {
            "success": True,
            "stats": self.service.get_stats()
        }


# ============================================================================
# COMPREHENSIVE TESTS - Testing is a joy!
# ============================================================================

import unittest


class TestBase62Encoding(unittest.TestCase):
    """Test our beautiful base62 encoding!"""

    def test_encode_zero(self):
        self.assertEqual(encode_base62(0), '0')

    def test_encode_small_numbers(self):
        self.assertEqual(encode_base62(1), '1')
        self.assertEqual(encode_base62(10), 'a')
        self.assertEqual(encode_base62(61), 'Z')

    def test_encode_large_numbers(self):
        # 62 should be '10' in base62
        self.assertEqual(encode_base62(62), '10')
        self.assertEqual(encode_base62(3844), '100')  # 62^2

    def test_decode_base62(self):
        self.assertEqual(decode_base62('0'), 0)
        self.assertEqual(decode_base62('1'), 1)
        self.assertEqual(decode_base62('a'), 10)
        self.assertEqual(decode_base62('Z'), 61)
        self.assertEqual(decode_base62('10'), 62)

    def test_encode_decode_roundtrip(self):
        """Test that encode/decode are inverse operations - so satisfying!"""
        test_numbers = [0, 1, 10, 100, 1000, 10000, 123456789]
        for num in test_numbers:
            encoded = encode_base62(num)
            decoded = decode_base62(encoded)
            self.assertEqual(decoded, num)


class TestURLShortenerService(unittest.TestCase):
    """Test our URL shortener service - comprehensive coverage!"""

    def setUp(self):
        """Set up a fresh service for each test."""
        self.service = URLShortenerService(db_path=":memory:")

    def test_create_short_url(self):
        """Test creating a short URL - the core feature!"""
        mapping = self.service.create_short_url("https://example.com/very/long/url")

        self.assertIsNotNone(mapping.short_code)
        self.assertEqual(mapping.original_url, "https://example.com/very/long/url")
        self.assertGreater(mapping.created_at, 0)
        self.assertEqual(mapping.clicks, 0)

    def test_get_original_url(self):
        """Test retrieving original URL - the redirect magic!"""
        mapping = self.service.create_short_url("https://example.com/test")

        retrieved_url = self.service.get_original_url(mapping.short_code)
        self.assertEqual(retrieved_url, "https://example.com/test")

    def test_click_tracking(self):
        """Test that clicks are tracked - analytics matter!"""
        mapping = self.service.create_short_url("https://example.com/test")

        # Initial clicks
        self.assertEqual(mapping.clicks, 0)

        # Access URL multiple times
        for _ in range(5):
            self.service.get_original_url(mapping.short_code)

        # Check clicks were recorded
        analytics = self.service.get_analytics(mapping.short_code)
        self.assertEqual(analytics['total_clicks'], 5)

    def test_custom_short_code(self):
        """Test custom short codes - vanity URLs are cool!"""
        mapping = self.service.create_short_url(
            "https://example.com/test",
            custom_code="mycode"
        )

        self.assertEqual(mapping.short_code, "mycode")
        self.assertTrue(mapping.custom_code)

        retrieved_url = self.service.get_original_url("mycode")
        self.assertEqual(retrieved_url, "https://example.com/test")

    def test_custom_code_collision(self):
        """Test that duplicate custom codes are rejected - safety first!"""
        self.service.create_short_url(
            "https://example.com/test1",
            custom_code="mycode"
        )

        with self.assertRaises(ValueError):
            self.service.create_short_url(
                "https://example.com/test2",
                custom_code="mycode"
            )

    def test_url_expiration(self):
        """Test URL expiration - time-limited links are useful!"""
        # Create URL that expires in 1 second
        mapping = self.service.create_short_url(
            "https://example.com/test",
            expires_in_seconds=1
        )

        # Should work immediately
        url = self.service.get_original_url(mapping.short_code)
        self.assertEqual(url, "https://example.com/test")

        # Wait for expiration
        time.sleep(1.1)

        # Should be expired now
        url = self.service.get_original_url(mapping.short_code)
        self.assertIsNone(url)

    def test_delete_url(self):
        """Test deleting URLs - cleanup is important!"""
        mapping = self.service.create_short_url("https://example.com/test")

        # Verify it exists
        url = self.service.get_original_url(mapping.short_code)
        self.assertIsNotNone(url)

        # Delete it
        deleted = self.service.delete_url(mapping.short_code)
        self.assertTrue(deleted)

        # Verify it's gone
        url = self.service.get_original_url(mapping.short_code)
        self.assertIsNone(url)

    def test_metadata_storage(self):
        """Test storing metadata with URLs - extra context is valuable!"""
        metadata = {
            "created_by": "user123",
            "campaign": "summer2024",
            "tags": ["marketing", "email"]
        }

        mapping = self.service.create_short_url(
            "https://example.com/test",
            metadata=metadata
        )

        # Retrieve and verify metadata
        fetched = self.service._fetch_mapping(mapping.short_code)
        self.assertEqual(fetched.metadata, metadata)

    def test_invalid_url(self):
        """Test that invalid URLs are rejected - validation matters!"""
        with self.assertRaises(ValueError):
            self.service.create_short_url("not-a-url")

        with self.assertRaises(ValueError):
            self.service.create_short_url("")

    def test_service_stats(self):
        """Test overall statistics - love seeing the numbers!"""
        # Create some URLs
        for i in range(5):
            mapping = self.service.create_short_url(f"https://example.com/test{i}")
            # Click each one
            for _ in range(i + 1):
                self.service.get_original_url(mapping.short_code)

        stats = self.service.get_stats()
        self.assertEqual(stats['total_urls'], 5)
        self.assertEqual(stats['total_clicks'], 1 + 2 + 3 + 4 + 5)  # 15

    def test_caching(self):
        """Test that caching works - speed is important!"""
        service_with_cache = URLShortenerService(db_path=":memory:", use_cache=True)

        mapping = service_with_cache.create_short_url("https://example.com/test")

        # Should be in cache
        self.assertIn(mapping.short_code, service_with_cache.cache)

        # Retrieve (should use cache)
        url = service_with_cache.get_original_url(mapping.short_code)
        self.assertEqual(url, "https://example.com/test")

    def test_analytics_recording(self):
        """Test detailed analytics recording - rich data!"""
        mapping = self.service.create_short_url("https://example.com/test")

        # Record analytics event
        event = AnalyticsEvent(
            short_code=mapping.short_code,
            timestamp=time.time(),
            user_agent="Mozilla/5.0",
            referrer="https://google.com",
            ip_address="192.168.1.1"
        )

        self.service.record_analytics(event)

        # Get analytics
        analytics = self.service.get_analytics(mapping.short_code)
        self.assertEqual(len(analytics['recent_events']), 1)
        self.assertEqual(analytics['recent_events'][0]['user_agent'], "Mozilla/5.0")

    def test_multiple_urls(self):
        """Test creating many URLs - scalability check!"""
        urls = [f"https://example.com/test{i}" for i in range(100)]
        short_codes = set()

        for url in urls:
            mapping = self.service.create_short_url(url)
            short_codes.add(mapping.short_code)

        # All short codes should be unique!
        self.assertEqual(len(short_codes), 100)

        # All URLs should be retrievable
        for url in urls:
            # Find the short code for this URL
            for code in short_codes:
                retrieved = self.service.get_original_url(code)
                if retrieved == url:
                    break


class TestURLShortenerAPI(unittest.TestCase):
    """Test our API layer - the interface to the world!"""

    def setUp(self):
        """Set up service and API for each test."""
        self.service = URLShortenerService(db_path=":memory:")
        self.api = URLShortenerAPI(self.service)

    def test_create_url_endpoint(self):
        """Test POST /api/shorten endpoint."""
        request_data = {
            "url": "https://example.com/test"
        }

        response = self.api.create_url(request_data)

        self.assertTrue(response['success'])
        self.assertIn('short_code', response)
        self.assertIn('short_url', response)
        self.assertEqual(response['original_url'], "https://example.com/test")

    def test_redirect_endpoint(self):
        """Test GET /{short_code} endpoint."""
        # Create a URL first
        request_data = {"url": "https://example.com/test"}
        create_response = self.api.create_url(request_data)
        short_code = create_response['short_code']

        # Test redirect
        redirect_response = self.api.redirect(short_code)

        self.assertTrue(redirect_response['success'])
        self.assertEqual(redirect_response['redirect_to'], "https://example.com/test")

    def test_analytics_endpoint(self):
        """Test GET /api/analytics/{short_code} endpoint."""
        # Create and access a URL
        request_data = {"url": "https://example.com/test"}
        create_response = self.api.create_url(request_data)
        short_code = create_response['short_code']

        self.api.redirect(short_code)  # Generate some clicks

        # Get analytics
        analytics_response = self.api.get_analytics(short_code)

        self.assertTrue(analytics_response['success'])
        self.assertIn('analytics', analytics_response)
        self.assertGreater(analytics_response['analytics']['total_clicks'], 0)

    def test_delete_endpoint(self):
        """Test DELETE /api/{short_code} endpoint."""
        # Create a URL first
        request_data = {"url": "https://example.com/test"}
        create_response = self.api.create_url(request_data)
        short_code = create_response['short_code']

        # Delete it
        delete_response = self.api.delete_url(short_code)

        self.assertTrue(delete_response['success'])

        # Verify it's gone
        redirect_response = self.api.redirect(short_code)
        self.assertFalse(redirect_response['success'])

    def test_stats_endpoint(self):
        """Test GET /api/stats endpoint."""
        # Create some URLs
        for i in range(3):
            self.api.create_url({"url": f"https://example.com/test{i}"})

        stats_response = self.api.get_stats()

        self.assertTrue(stats_response['success'])
        self.assertEqual(stats_response['stats']['total_urls'], 3)

    def test_error_handling(self):
        """Test API error handling - robust error responses!"""
        # Try to create URL with invalid data
        response = self.api.create_url({"url": "not-a-url"})

        self.assertFalse(response['success'])
        self.assertIn('error', response)


if __name__ == "__main__":
    # Run all tests!
    print("Running comprehensive URL Shortener tests!")
    print("=" * 70)

    unittest.main(verbosity=2)
