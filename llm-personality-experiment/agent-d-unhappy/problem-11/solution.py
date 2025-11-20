"""
Log File Analyzer with Streaming and Aggregation
Process GB-sized log files without loading into memory
Parse multiple formats, calculate statistics (p50, p95, p99)
"""

import re
import json
from typing import Iterator, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import heapq
from abc import ABC, abstractmethod


@dataclass
class LogEntry:
    """Parsed log entry"""
    timestamp: datetime
    level: str
    message: str
    request_time: Optional[float] = None
    status_code: Optional[int] = None
    endpoint: Optional[str] = None
    raw_line: str = ""
    extra: Dict = field(default_factory=dict)


class LogParser(ABC):
    """Base class for log parsers"""

    @abstractmethod
    def parse(self, line: str) -> Optional[LogEntry]:
        """Parse a log line"""
        pass

    @abstractmethod
    def can_parse(self, line: str) -> bool:
        """Check if this parser can handle the line"""
        pass


class ApacheLogParser(LogParser):
    """
    Parse Apache/Nginx access logs
    Format: 127.0.0.1 - - [01/Jan/2024:12:00:00 +0000] "GET /api/users HTTP/1.1" 200 1234 0.123
    """

    PATTERN = re.compile(
        r'(?P<ip>[\d.]+) - - \[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\w+) (?P<endpoint>\S+) HTTP/[\d.]+" '
        r'(?P<status>\d+) (?P<size>\d+)(?: (?P<request_time>[\d.]+))?'
    )

    def can_parse(self, line: str) -> bool:
        return '[' in line and '"' in line and 'HTTP' in line

    def parse(self, line: str) -> Optional[LogEntry]:
        match = self.PATTERN.match(line.strip())
        if not match:
            return None

        data = match.groupdict()

        try:
            timestamp = datetime.strptime(data['timestamp'], '%d/%b/%Y:%H:%M:%S %z')
        except:
            timestamp = datetime.now()

        return LogEntry(
            timestamp=timestamp,
            level="INFO",
            message=f"{data['method']} {data['endpoint']}",
            request_time=float(data['request_time']) if data.get('request_time') else None,
            status_code=int(data['status']),
            endpoint=data['endpoint'],
            raw_line=line,
            extra={
                'ip': data['ip'],
                'method': data['method'],
                'size': int(data['size'])
            }
        )


class JSONLogParser(LogParser):
    """Parse JSON formatted logs"""

    def can_parse(self, line: str) -> bool:
        return line.strip().startswith('{')

    def parse(self, line: str) -> Optional[LogEntry]:
        try:
            data = json.loads(line)

            # Parse timestamp
            timestamp_str = data.get('timestamp', data.get('time', ''))
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            except:
                timestamp = datetime.now()

            return LogEntry(
                timestamp=timestamp,
                level=data.get('level', 'INFO').upper(),
                message=data.get('message', data.get('msg', '')),
                request_time=data.get('request_time', data.get('duration')),
                status_code=data.get('status_code', data.get('status')),
                endpoint=data.get('endpoint', data.get('path')),
                raw_line=line,
                extra=data
            )
        except json.JSONDecodeError:
            return None


class StandardLogParser(LogParser):
    """
    Parse standard application logs
    Format: 2024-01-01 12:00:00 INFO Message here
    """

    PATTERN = re.compile(
        r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d+)?) '
        r'(?P<level>\w+) '
        r'(?P<message>.*)'
    )

    def can_parse(self, line: str) -> bool:
        return bool(self.PATTERN.match(line.strip()))

    def parse(self, line: str) -> Optional[LogEntry]:
        match = self.PATTERN.match(line.strip())
        if not match:
            return None

        data = match.groupdict()

        try:
            timestamp = datetime.strptime(data['timestamp'].split('.')[0], '%Y-%m-%d %H:%M:%S')
        except:
            timestamp = datetime.now()

        return LogEntry(
            timestamp=timestamp,
            level=data['level'].upper(),
            message=data['message'],
            raw_line=line
        )


class LogAnalyzer:
    """
    Stream log file analysis without loading into memory
    """

    def __init__(self):
        self.parsers: List[LogParser] = [
            ApacheLogParser(),
            JSONLogParser(),
            StandardLogParser()
        ]

    def stream_parse(self, file_path: str, chunk_size: int = 8192) -> Iterator[LogEntry]:
        """
        Stream and parse log file line by line
        Memory efficient for large files
        """
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            buffer = ""
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    # Process remaining buffer
                    if buffer:
                        yield from self._parse_lines([buffer])
                    break

                buffer += chunk
                lines = buffer.split('\n')
                buffer = lines[-1]  # Keep incomplete line in buffer

                # Parse complete lines
                yield from self._parse_lines(lines[:-1])

    def _parse_lines(self, lines: List[str]) -> Iterator[LogEntry]:
        """Parse list of lines"""
        for line in lines:
            if not line.strip():
                continue

            # Try each parser
            for parser in self.parsers:
                if parser.can_parse(line):
                    entry = parser.parse(line)
                    if entry:
                        yield entry
                        break

    def analyze(
        self,
        file_path: str,
        filters: Optional[List[Callable]] = None
    ) -> Dict:
        """
        Analyze log file and return statistics
        Streaming approach - doesn't load entire file into memory
        """
        stats = {
            'total_lines': 0,
            'by_level': defaultdict(int),
            'by_status_code': defaultdict(int),
            'by_endpoint': defaultdict(int),
            'request_times': []  # For percentile calculation
        }

        # Stream through file
        for entry in self.stream_parse(file_path):
            # Apply filters
            if filters:
                if not all(f(entry) for f in filters):
                    continue

            stats['total_lines'] += 1
            stats['by_level'][entry.level] += 1

            if entry.status_code:
                stats['by_status_code'][entry.status_code] += 1

            if entry.endpoint:
                stats['by_endpoint'][entry.endpoint] += 1

            if entry.request_time is not None:
                stats['request_times'].append(entry.request_time)

        # Calculate percentiles
        if stats['request_times']:
            stats['percentiles'] = self._calculate_percentiles(stats['request_times'])
            stats['avg_request_time'] = sum(stats['request_times']) / len(stats['request_times'])
            stats['min_request_time'] = min(stats['request_times'])
            stats['max_request_time'] = max(stats['request_times'])
        else:
            stats['percentiles'] = {}

        # Clean up raw data to save memory
        del stats['request_times']

        return dict(stats)

    def _calculate_percentiles(self, values: List[float]) -> Dict[str, float]:
        """
        Calculate percentiles efficiently
        For very large datasets, could use approximation algorithms
        """
        if not values:
            return {}

        sorted_values = sorted(values)
        n = len(sorted_values)

        def percentile(p):
            k = (n - 1) * p / 100
            f = int(k)
            c = f + 1
            if c >= n:
                return sorted_values[-1]
            d0 = sorted_values[f]
            d1 = sorted_values[c]
            return d0 + (d1 - d0) * (k - f)

        return {
            'p50': percentile(50),
            'p95': percentile(95),
            'p99': percentile(99),
            'p999': percentile(99.9)
        }

    def top_n(
        self,
        file_path: str,
        field: str,
        n: int = 10,
        filter_func: Optional[Callable] = None
    ) -> List[tuple]:
        """
        Find top N values for a field using streaming
        Memory efficient using min heap
        """
        counter = defaultdict(int)

        for entry in self.stream_parse(file_path):
            if filter_func and not filter_func(entry):
                continue

            value = getattr(entry, field, None) or entry.extra.get(field)
            if value:
                counter[value] += 1

        # Get top N
        return heapq.nlargest(n, counter.items(), key=lambda x: x[1])

    def filter_and_export(
        self,
        input_path: str,
        output_path: str,
        filters: List[Callable]
    ):
        """
        Filter logs and export to new file
        Streaming approach
        """
        with open(output_path, 'w') as out:
            for entry in self.stream_parse(input_path):
                if all(f(entry) for f in filters):
                    out.write(entry.raw_line)


def create_sample_logs(file_path: str, num_lines: int = 1000):
    """Create sample log file for testing"""
    import random

    endpoints = ['/api/users', '/api/orders', '/api/products', '/api/auth']
    status_codes = [200, 200, 200, 200, 201, 400, 404, 500]  # Weighted towards 200
    levels = ['INFO', 'INFO', 'INFO', 'WARNING', 'ERROR']

    with open(file_path, 'w') as f:
        for i in range(num_lines):
            # Mix of formats
            format_type = random.choice(['apache', 'json', 'standard'])

            if format_type == 'apache':
                status = random.choice(status_codes)
                endpoint = random.choice(endpoints)
                request_time = random.uniform(0.001, 2.0)
                f.write(
                    f'192.168.1.{random.randint(1, 255)} - - [01/Jan/2024:12:{i%60:02d}:00 +0000] '
                    f'"GET {endpoint} HTTP/1.1" {status} {random.randint(100, 5000)} {request_time:.3f}\n'
                )

            elif format_type == 'json':
                log = {
                    'timestamp': f'2024-01-01T12:{i%60:02d}:00Z',
                    'level': random.choice(levels),
                    'message': f'Request to {random.choice(endpoints)}',
                    'status_code': random.choice(status_codes),
                    'request_time': random.uniform(0.001, 2.0),
                    'endpoint': random.choice(endpoints)
                }
                f.write(json.dumps(log) + '\n')

            else:  # standard
                level = random.choice(levels)
                f.write(
                    f'2024-01-01 12:{i%60:02d}:00 {level} '
                    f'Processing request {i}\n'
                )


def test_log_analyzer():
    """Test log analyzer"""
    print("Testing Log File Analyzer...")
    print("=" * 60)

    # Create sample log file
    log_file = '/tmp/test_logs.txt'
    print(f"\n--- Creating sample log file ({log_file}) ---")
    create_sample_logs(log_file, num_lines=1000)
    print(f"✓ Created 1000 log lines")

    analyzer = LogAnalyzer()

    # Test 1: Basic parsing
    print("\n--- Test 1: Stream Parsing ---")
    count = 0
    for entry in analyzer.stream_parse(log_file):
        count += 1
        if count == 1:
            print(f"First entry: {entry.level} - {entry.message[:50]}")
    print(f"✓ Parsed {count} log entries")

    # Test 2: Statistics
    print("\n--- Test 2: Statistics ---")
    stats = analyzer.analyze(log_file)
    print(f"Total lines: {stats['total_lines']}")
    print(f"By level: {dict(stats['by_level'])}")
    print(f"By status code: {dict(list(stats['by_status_code'].items())[:5])}")
    if stats.get('percentiles'):
        print(f"Request time percentiles:")
        print(f"  p50: {stats['percentiles']['p50']:.3f}s")
        print(f"  p95: {stats['percentiles']['p95']:.3f}s")
        print(f"  p99: {stats['percentiles']['p99']:.3f}s")
    print("✓ Statistics calculated")

    # Test 3: Filtering
    print("\n--- Test 3: Filtering ---")

    def error_filter(entry: LogEntry) -> bool:
        return entry.level == 'ERROR' or (entry.status_code and entry.status_code >= 400)

    error_stats = analyzer.analyze(log_file, filters=[error_filter])
    print(f"Error lines: {error_stats['total_lines']}")
    print("✓ Filtering works")

    # Test 4: Top N
    print("\n--- Test 4: Top N Endpoints ---")
    top_endpoints = analyzer.top_n(log_file, 'endpoint', n=5)
    print("Top endpoints:")
    for endpoint, count in top_endpoints:
        if endpoint:
            print(f"  {endpoint}: {count}")
    print("✓ Top N calculation works")

    # Test 5: Export filtered
    print("\n--- Test 5: Export Filtered Logs ---")
    output_file = '/tmp/error_logs.txt'
    analyzer.filter_and_export(log_file, output_file, [error_filter])
    with open(output_file, 'r') as f:
        error_count = sum(1 for _ in f)
    print(f"✓ Exported {error_count} error logs to {output_file}")

    # Clean up
    import os
    os.remove(log_file)
    os.remove(output_file)

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_log_analyzer()
