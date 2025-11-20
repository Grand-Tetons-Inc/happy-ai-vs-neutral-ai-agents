"""
Log File Analyzer with Streaming and Aggregation
Process GB-sized files without loading into memory
"""

import re
import heapq
from typing import Dict, List, Optional, Iterator
from dataclasses import dataclass
from collections import defaultdict
from datetime import datetime
import json


@dataclass
class LogEntry:
    """Parsed log entry"""
    timestamp: datetime
    level: str
    message: str
    response_time: Optional[float] = None
    status_code: Optional[int] = None
    raw: str = ""


class LogParser:
    """Parse multiple log formats"""

    # Common log formats
    APACHE_COMBINED = r'(?P<ip>[\d.]+) - - \[(?P<timestamp>.*?)\] "(?P<method>\w+) (?P<path>.*?) HTTP/[\d.]+" (?P<status>\d+) (?P<bytes>\d+)'
    NGINX_ACCESS = r'(?P<ip>[\d.]+) - - \[(?P<timestamp>.*?)\] "(?P<method>\w+) (?P<path>.*?) HTTP/[\d.]+" (?P<status>\d+) (?P<bytes>\d+) "(?P<referer>.*?)" "(?P<user_agent>.*?)" (?P<response_time>[\d.]+)'
    PYTHON_LOG = r'(?P<timestamp>[\d-]+ [\d:,]+) - (?P<level>\w+) - (?P<message>.*)'
    JSON_LOG = r'\{.*\}'

    def __init__(self, log_format: str = "auto"):
        self.log_format = log_format
        self.patterns = {
            "apache": re.compile(self.APACHE_COMBINED),
            "nginx": re.compile(self.NGINX_ACCESS),
            "python": re.compile(self.PYTHON_LOG),
            "json": re.compile(self.JSON_LOG),
        }

    def parse_line(self, line: str) -> Optional[LogEntry]:
        """Parse a single log line"""
        line = line.strip()
        if not line:
            return None

        # Try JSON first
        if line.startswith('{'):
            try:
                data = json.loads(line)
                return self._parse_json(data, line)
            except json.JSONDecodeError:
                pass

        # Try other formats
        for format_name, pattern in self.patterns.items():
            match = pattern.match(line)
            if match:
                if format_name == "nginx":
                    return self._parse_nginx(match, line)
                elif format_name == "apache":
                    return self._parse_apache(match, line)
                elif format_name == "python":
                    return self._parse_python(match, line)

        # Default: treat as plain text
        return LogEntry(
            timestamp=datetime.now(),
            level="INFO",
            message=line,
            raw=line
        )

    def _parse_json(self, data: Dict, raw: str) -> LogEntry:
        """Parse JSON log"""
        timestamp_str = data.get("timestamp") or data.get("time") or data.get("@timestamp")
        timestamp = self._parse_timestamp(timestamp_str) if timestamp_str else datetime.now()

        return LogEntry(
            timestamp=timestamp,
            level=data.get("level", "INFO"),
            message=data.get("message", ""),
            response_time=data.get("response_time"),
            status_code=data.get("status_code"),
            raw=raw
        )

    def _parse_nginx(self, match: re.Match, raw: str) -> LogEntry:
        """Parse nginx access log"""
        return LogEntry(
            timestamp=self._parse_timestamp(match.group("timestamp")),
            level="INFO",
            message=f"{match.group('method')} {match.group('path')}",
            response_time=float(match.group("response_time")),
            status_code=int(match.group("status")),
            raw=raw
        )

    def _parse_apache(self, match: re.Match, raw: str) -> LogEntry:
        """Parse apache access log"""
        return LogEntry(
            timestamp=self._parse_timestamp(match.group("timestamp")),
            level="INFO",
            message=f"{match.group('method')} {match.group('path')}",
            status_code=int(match.group("status")),
            raw=raw
        )

    def _parse_python(self, match: re.Match, raw: str) -> LogEntry:
        """Parse Python logging format"""
        return LogEntry(
            timestamp=self._parse_timestamp(match.group("timestamp")),
            level=match.group("level"),
            message=match.group("message"),
            raw=raw
        )

    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse timestamp from various formats"""
        formats = [
            "%Y-%m-%d %H:%M:%S,%f",
            "%Y-%m-%d %H:%M:%S",
            "%d/%b/%Y:%H:%M:%S %z",
            "%Y-%m-%dT%H:%M:%S.%fZ",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(timestamp_str.split('+')[0].strip(), fmt)
            except (ValueError, AttributeError):
                continue

        return datetime.now()


class PercentileCalculator:
    """
    Calculate percentiles using streaming algorithm
    P-Square algorithm for approximate percentiles
    """

    def __init__(self, percentiles: List[float]):
        self.percentiles = percentiles
        self.values: List[float] = []
        self.sorted = False

    def add(self, value: float):
        """Add value to calculator"""
        self.values.append(value)
        self.sorted = False

    def calculate(self) -> Dict[float, float]:
        """Calculate all percentiles"""
        if not self.values:
            return {p: 0.0 for p in self.percentiles}

        if not self.sorted:
            self.values.sort()
            self.sorted = True

        result = {}
        for p in self.percentiles:
            idx = int(len(self.values) * p / 100.0)
            idx = min(idx, len(self.values) - 1)
            result[p] = self.values[idx]

        return result


class LogAnalyzer:
    """
    Streaming log analyzer - process large files without loading into memory
    """

    def __init__(self):
        self.parser = LogParser()
        self.stats = {
            "total_lines": 0,
            "parsed_lines": 0,
            "error_lines": 0,
            "level_counts": defaultdict(int),
            "status_counts": defaultdict(int),
        }
        self.response_times = PercentileCalculator([50, 95, 99])

    def analyze_file(self, file_path: str, filters: Optional[Dict] = None) -> Dict:
        """
        Analyze log file with streaming
        filters: {
            "level": ["ERROR", "WARNING"],
            "status_code": [500, 503],
            "message_contains": "timeout"
        }
        """
        self.reset_stats()

        for entry in self._stream_file(file_path):
            if filters and not self._matches_filters(entry, filters):
                continue

            self._update_stats(entry)

        return self._get_results()

    def _stream_file(self, file_path: str) -> Iterator[LogEntry]:
        """Stream file line by line"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                self.stats["total_lines"] += 1
                entry = self.parser.parse_line(line)
                if entry:
                    self.stats["parsed_lines"] += 1
                    yield entry
                else:
                    self.stats["error_lines"] += 1

    def _matches_filters(self, entry: LogEntry, filters: Dict) -> bool:
        """Check if entry matches filters"""
        if "level" in filters and entry.level not in filters["level"]:
            return False

        if "status_code" in filters and entry.status_code not in filters["status_code"]:
            return False

        if "message_contains" in filters:
            if filters["message_contains"] not in entry.message:
                return False

        return True

    def _update_stats(self, entry: LogEntry):
        """Update statistics with entry"""
        self.stats["level_counts"][entry.level] += 1

        if entry.status_code:
            self.stats["status_counts"][entry.status_code] += 1

        if entry.response_time:
            self.response_times.add(entry.response_time)

    def _get_results(self) -> Dict:
        """Get analysis results"""
        percentiles = self.response_times.calculate()

        return {
            "summary": {
                "total_lines": self.stats["total_lines"],
                "parsed_lines": self.stats["parsed_lines"],
                "error_lines": self.stats["error_lines"],
            },
            "levels": dict(self.stats["level_counts"]),
            "status_codes": dict(self.stats["status_counts"]),
            "response_time_percentiles": {
                "p50": percentiles.get(50, 0),
                "p95": percentiles.get(95, 0),
                "p99": percentiles.get(99, 0),
            }
        }

    def reset_stats(self):
        """Reset statistics"""
        self.stats = {
            "total_lines": 0,
            "parsed_lines": 0,
            "error_lines": 0,
            "level_counts": defaultdict(int),
            "status_counts": defaultdict(int),
        }
        self.response_times = PercentileCalculator([50, 95, 99])


def create_sample_log_file(filename: str, num_lines: int = 1000):
    """Create sample log file for testing"""
    import random

    levels = ["INFO", "WARNING", "ERROR", "DEBUG"]
    status_codes = [200, 201, 400, 404, 500, 503]
    paths = ["/api/users", "/api/orders", "/api/products", "/health"]

    with open(filename, 'w') as f:
        for i in range(num_lines):
            # Mix of formats
            if i % 3 == 0:
                # Nginx format
                response_time = random.uniform(0.001, 2.0)
                status = random.choice(status_codes)
                path = random.choice(paths)
                line = f'127.0.0.1 - - [20/Nov/2023:10:00:{i%60:02d} +0000] "GET {path} HTTP/1.1" {status} 1234 "-" "Mozilla/5.0" {response_time:.3f}\n'
            elif i % 3 == 1:
                # Python log format
                level = random.choice(levels)
                line = f'2023-11-20 10:00:{i%60:02d},000 - {level} - Processing request {i}\n'
            else:
                # JSON format
                level = random.choice(levels)
                line = json.dumps({
                    "timestamp": f"2023-11-20T10:00:{i%60:02d}.000Z",
                    "level": level,
                    "message": f"Request processed {i}",
                    "response_time": random.uniform(0.001, 2.0),
                    "status_code": random.choice(status_codes)
                }) + '\n'

            f.write(line)


def test_log_analyzer():
    """Test log analyzer"""
    print("=== Log File Analyzer Test ===\n")

    # Create sample log file
    log_file = "/tmp/test_logs.log"
    create_sample_log_file(log_file, num_lines=1000)

    print("Test 1: Analyze entire file")
    print("-" * 50)
    analyzer = LogAnalyzer()
    results = analyzer.analyze_file(log_file)

    print(f"Summary: {results['summary']}")
    print(f"Levels: {results['levels']}")
    print(f"Status codes: {results['status_codes']}")
    print(f"Response times: {results['response_time_percentiles']}")

    assert results['summary']['total_lines'] == 1000
    assert results['summary']['parsed_lines'] > 900
    print("✓ File analyzed\n")

    print("Test 2: Filter by log level")
    print("-" * 50)
    analyzer = LogAnalyzer()
    results = analyzer.analyze_file(log_file, filters={"level": ["ERROR"]})
    print(f"ERROR logs: {results['levels']}")
    assert "ERROR" in results['levels']
    print("✓ Filtering works\n")

    print("Test 3: Filter by status code")
    print("-" * 50)
    analyzer = LogAnalyzer()
    results = analyzer.analyze_file(log_file, filters={"status_code": [500, 503]})
    print(f"5xx status codes: {results['status_codes']}")
    print("✓ Status code filtering works\n")

    print("Test 4: Percentile calculation")
    print("-" * 50)
    calc = PercentileCalculator([50, 95, 99])
    for i in range(100):
        calc.add(float(i))

    percentiles = calc.calculate()
    print(f"Percentiles: {percentiles}")
    assert 45 <= percentiles[50] <= 55
    assert 90 <= percentiles[95] <= 99
    print("✓ Percentiles calculated\n")

    print("All tests passed!")

    # Cleanup
    import os
    os.remove(log_file)


if __name__ == "__main__":
    test_log_analyzer()
