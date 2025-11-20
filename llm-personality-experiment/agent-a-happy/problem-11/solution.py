"""
Log File Analyzer - Stream Processing at Scale! 📊

Process GB-sized log files efficiently using streaming!
Calculate statistics (p50, p95, p99), parse multiple formats!
"""

import re
from typing import Dict, List, Iterator
from dataclasses import dataclass
from datetime import datetime
from collections import defaultdict
import statistics


@dataclass
class LogEntry:
    """Parsed log entry"""
    timestamp: datetime
    level: str
    message: str
    response_time: float = 0.0
    status_code: int = 0
    path: str = ""


class LogParser:
    """Parse multiple log formats!"""

    # Common Apache/Nginx format
    APACHE_REGEX = re.compile(
        r'(?P<ip>[\d.]+) - - \[(?P<timestamp>[^\]]+)\] "(?P<method>\w+) (?P<path>[^ ]+) [^"]+" '
        r'(?P<status>\d+) \d+ "(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)" (?P<response_time>[\d.]+)'
    )

    # Application log format
    APP_LOG_REGEX = re.compile(
        r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[(?P<level>\w+)\] (?P<message>.*)'
    )

    def parse_line(self, line: str) -> LogEntry:
        """Parse a single log line"""
        # Try Apache/Nginx format first
        match = self.APACHE_REGEX.match(line)
        if match:
            data = match.groupdict()
            return LogEntry(
                timestamp=datetime.strptime(data['timestamp'], '%d/%b/%Y:%H:%M:%S %z'),
                level='INFO',
                message=f"{data['method']} {data['path']}",
                response_time=float(data['response_time']),
                status_code=int(data['status']),
                path=data['path']
            )

        # Try application log format
        match = self.APP_LOG_REGEX.match(line)
        if match:
            data = match.groupdict()
            return LogEntry(
                timestamp=datetime.strptime(data['timestamp'], '%Y-%m-%d %H:%M:%S'),
                level=data['level'],
                message=data['message']
            )

        # Fallback: treat as plain message
        return LogEntry(
            timestamp=datetime.now(),
            level='UNKNOWN',
            message=line.strip()
        )


class LogAnalyzer:
    """
    Stream-based log analyzer - handles GB files without loading into memory!

    This is the magic of streaming - process one line at a time! 🌊
    """

    def __init__(self):
        self.parser = LogParser()

    def analyze_file(self, file_path: str, filter_level: str = None) -> Dict:
        """Analyze log file with streaming processing"""
        stats = {
            'total_lines': 0,
            'by_level': defaultdict(int),
            'status_codes': defaultdict(int),
            'response_times': [],
            'errors': [],
            'paths': defaultdict(int)
        }

        # Stream process file line by line
        for entry in self._stream_parse(file_path):
            if filter_level and entry.level != filter_level:
                continue

            stats['total_lines'] += 1
            stats['by_level'][entry.level] += 1

            if entry.response_time > 0:
                stats['response_times'].append(entry.response_time)

            if entry.status_code > 0:
                stats['status_codes'][entry.status_code] += 1

            if entry.level in ['ERROR', 'CRITICAL']:
                stats['errors'].append({
                    'timestamp': entry.timestamp,
                    'message': entry.message
                })

            if entry.path:
                stats['paths'][entry.path] += 1

        # Calculate percentiles
        if stats['response_times']:
            stats['percentiles'] = self._calculate_percentiles(stats['response_times'])

        # Top paths
        stats['top_paths'] = sorted(
            stats['paths'].items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]

        return stats

    def _stream_parse(self, file_path: str) -> Iterator[LogEntry]:
        """Stream parse file line by line - memory efficient!"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if line.strip():
                    yield self.parser.parse_line(line)

    def _calculate_percentiles(self, values: List[float]) -> Dict:
        """Calculate p50, p95, p99 percentiles"""
        sorted_values = sorted(values)
        n = len(sorted_values)

        return {
            'p50': sorted_values[int(n * 0.50)],
            'p95': sorted_values[int(n * 0.95)],
            'p99': sorted_values[int(n * 0.99)],
            'mean': statistics.mean(values),
            'min': min(values),
            'max': max(values)
        }

    def format_output(self, stats: Dict) -> str:
        """Format analysis results nicely"""
        output = []
        output.append("=" * 70)
        output.append("LOG ANALYSIS REPORT")
        output.append("=" * 70)
        output.append(f"\nTotal Lines Analyzed: {stats['total_lines']}")

        output.append("\n📊 By Log Level:")
        for level, count in sorted(stats['by_level'].items()):
            output.append(f"  {level}: {count}")

        if 'percentiles' in stats:
            output.append("\n⚡ Response Time Statistics (seconds):")
            p = stats['percentiles']
            output.append(f"  Mean: {p['mean']:.3f}s")
            output.append(f"  P50 (median): {p['p50']:.3f}s")
            output.append(f"  P95: {p['p95']:.3f}s")
            output.append(f"  P99: {p['p99']:.3f}s")
            output.append(f"  Min: {p['min']:.3f}s, Max: {p['max']:.3f}s")

        if stats['status_codes']:
            output.append("\n📈 HTTP Status Codes:")
            for code, count in sorted(stats['status_codes'].items()):
                output.append(f"  {code}: {count}")

        if stats['top_paths']:
            output.append("\n🔥 Top 10 Paths:")
            for path, count in stats['top_paths'][:10]:
                output.append(f"  {path}: {count} requests")

        if stats['errors']:
            output.append(f"\n❌ Errors: {len(stats['errors'])} found")
            output.append("  Recent errors:")
            for error in stats['errors'][:5]:
                output.append(f"    [{error['timestamp']}] {error['message']}")

        output.append("\n" + "=" * 70)
        return "\n".join(output)


def test_log_analyzer():
    """Test log analyzer with sample data!"""
    print("🎯 Testing Log File Analyzer!\n")

    # Create sample log file
    sample_logs = [
        '192.168.1.1 - - [20/Nov/2024:10:15:23 +0000] "GET /api/users HTTP/1.1" 200 1234 "-" "Mozilla/5.0" 0.125',
        '192.168.1.2 - - [20/Nov/2024:10:15:24 +0000] "POST /api/orders HTTP/1.1" 201 567 "-" "Mozilla/5.0" 0.342',
        '2024-11-20 10:15:25 [INFO] Application started successfully',
        '2024-11-20 10:15:26 [ERROR] Database connection failed',
        '192.168.1.3 - - [20/Nov/2024:10:15:27 +0000] "GET /api/products HTTP/1.1" 200 890 "-" "curl/7.0" 0.089',
        '2024-11-20 10:15:28 [WARNING] High memory usage detected',
        '192.168.1.1 - - [20/Nov/2024:10:15:29 +0000] "GET /api/users HTTP/1.1" 200 1234 "-" "Mozilla/5.0" 0.156',
        '192.168.1.4 - - [20/Nov/2024:10:15:30 +0000] "GET /api/stats HTTP/1.1" 500 0 "-" "Mozilla/5.0" 1.234',
        '2024-11-20 10:15:31 [ERROR] Failed to process payment',
        '192.168.1.5 - - [20/Nov/2024:10:15:32 +0000] "GET /api/users HTTP/1.1" 200 1234 "-" "Mozilla/5.0" 0.098',
    ]

    # Write sample log file
    log_file = '/tmp/test_log.log'
    with open(log_file, 'w') as f:
        f.write('\n'.join(sample_logs))

    # Analyze
    analyzer = LogAnalyzer()
    stats = analyzer.analyze_file(log_file)

    # Display results
    report = analyzer.format_output(stats)
    print(report)

    # Verify
    assert stats['total_lines'] == 10
    assert stats['by_level']['INFO'] >= 1
    assert stats['by_level']['ERROR'] >= 2
    assert len(stats['response_times']) > 0
    assert 'percentiles' in stats

    print("\n🎉 Log analyzer works perfectly!")
    print("\n💡 Key features:")
    print("   📊 Stream processing - handles GB files!")
    print("   📈 Percentile calculation (p50, p95, p99)")
    print("   🔍 Multiple format parsing")
    print("   🎯 Filtering and aggregation")
    print("   ⚡ Memory efficient - one line at a time!")


if __name__ == "__main__":
    test_log_analyzer()
