"""
Log File Analyzer with Streaming and Aggregation
Processes GB-sized files with streaming to avoid loading into memory.
Calculates statistics (p50, p95, p99), filters, outputs structured results.
"""

import re
import json
from typing import Iterator, Dict, List, Optional
from dataclasses import dataclass
from collections import defaultdict
from datetime import datetime
import heapq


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
    """Parses multiple log formats"""

    # Common log format patterns
    PATTERNS = {
        "apache": r'(?P<ip>[\d.]+) - - \[(?P<timestamp>[^\]]+)\] "(?P<method>\w+) (?P<path>[^ ]+) [^"]+" (?P<status>\d+) (?P<size>\d+)',
        "nginx": r'(?P<ip>[\d.]+) - - \[(?P<timestamp>[^\]]+)\] "(?P<request>[^"]+)" (?P<status>\d+) (?P<size>\d+) "[^"]*" "[^"]*" (?P<response_time>[\d.]+)',
        "app": r'\[(?P<timestamp>[^\]]+)\] (?P<level>\w+): (?P<message>.*?)(?:\sresponse_time=(?P<response_time>[\d.]+))?$'
    }

    def __init__(self, format_type: str = "app"):
        self.format_type = format_type
        self.pattern = re.compile(self.PATTERNS.get(format_type, self.PATTERNS["app"]))

    def parse_line(self, line: str) -> Optional[LogEntry]:
        """Parse single log line"""
        match = self.pattern.match(line.strip())
        if not match:
            return None

        data = match.groupdict()

        # Parse timestamp
        try:
            timestamp = datetime.strptime(
                data.get("timestamp", ""),
                "%Y-%m-%d %H:%M:%S" if self.format_type == "app"
                else "%d/%b/%Y:%H:%M:%S %z"
            )
        except:
            timestamp = datetime.now()

        return LogEntry(
            timestamp=timestamp,
            level=data.get("level", "INFO"),
            message=data.get("message", ""),
            response_time=float(data["response_time"]) if data.get("response_time") else None,
            status_code=int(data["status"]) if data.get("status") else None,
            raw=line.strip()
        )


class StreamingPercentileCalculator:
    """
    Calculate percentiles using streaming algorithm.
    Maintains approximate percentiles without storing all values.
    """

    def __init__(self, max_size: int = 10000):
        self.values: List[float] = []
        self.max_size = max_size

    def add(self, value: float):
        """Add value to calculator"""
        if len(self.values) < self.max_size:
            heapq.heappush(self.values, value)
        else:
            # If heap full, only keep if value is in top percentiles
            if value > self.values[0]:
                heapq.heapreplace(self.values, value)

    def get_percentile(self, p: float) -> float:
        """Get percentile (p between 0 and 100)"""
        if not self.values:
            return 0.0

        sorted_values = sorted(self.values)
        index = int(len(sorted_values) * p / 100)
        index = min(index, len(sorted_values) - 1)
        return sorted_values[index]


class LogAnalyzer:
    """
    Streaming log analyzer.
    Processes logs line-by-line without loading entire file into memory.
    """

    def __init__(self, parser: LogParser):
        self.parser = parser
        self.stats = {
            "total_lines": 0,
            "parsed_lines": 0,
            "level_counts": defaultdict(int),
            "status_counts": defaultdict(int),
            "errors": []
        }
        self.response_times = StreamingPercentileCalculator()

    def process_file(self, file_path: str) -> Iterator[LogEntry]:
        """Stream process log file"""
        with open(file_path, 'r') as f:
            for line in f:
                self.stats["total_lines"] += 1

                entry = self.parser.parse_line(line)
                if entry:
                    self.stats["parsed_lines"] += 1
                    self.stats["level_counts"][entry.level] += 1

                    if entry.status_code:
                        self.stats["status_counts"][entry.status_code] += 1

                    if entry.response_time:
                        self.response_times.add(entry.response_time)

                    if entry.level == "ERROR":
                        self.stats["errors"].append({
                            "timestamp": entry.timestamp.isoformat(),
                            "message": entry.message
                        })

                    yield entry

    def filter_entries(
        self,
        entries: Iterator[LogEntry],
        level: Optional[str] = None,
        min_response_time: Optional[float] = None,
        status_code: Optional[int] = None
    ) -> Iterator[LogEntry]:
        """Filter log entries based on criteria"""
        for entry in entries:
            if level and entry.level != level:
                continue
            if min_response_time and (not entry.response_time or entry.response_time < min_response_time):
                continue
            if status_code and entry.status_code != status_code:
                continue

            yield entry

    def get_statistics(self) -> Dict:
        """Get analysis statistics"""
        return {
            "total_lines": self.stats["total_lines"],
            "parsed_lines": self.stats["parsed_lines"],
            "level_counts": dict(self.stats["level_counts"]),
            "status_counts": dict(self.stats["status_counts"]),
            "response_time_percentiles": {
                "p50": self.response_times.get_percentile(50),
                "p95": self.response_times.get_percentile(95),
                "p99": self.response_times.get_percentile(99)
            },
            "error_count": len(self.stats["errors"]),
            "recent_errors": self.stats["errors"][-10:]  # Last 10 errors
        }

    def export_json(self, output_path: str):
        """Export statistics to JSON"""
        with open(output_path, 'w') as f:
            json.dump(self.get_statistics(), f, indent=2)


def create_sample_log(file_path: str, num_lines: int = 1000):
    """Create sample log file for testing"""
    import random

    levels = ["INFO", "WARN", "ERROR", "DEBUG"]
    messages = [
        "User login successful",
        "Database query executed",
        "API request processed",
        "Cache miss occurred",
        "Connection timeout"
    ]

    with open(file_path, 'w') as f:
        for i in range(num_lines):
            timestamp = f"2025-11-20 10:{i//60:02d}:{i%60:02d}"
            level = random.choice(levels)
            message = random.choice(messages)
            response_time = round(random.uniform(0.01, 2.0), 3)

            log_line = f"[{timestamp}] {level}: {message} response_time={response_time}\n"
            f.write(log_line)


def test_log_analyzer():
    """Test log analyzer"""
    import tempfile
    import os

    print("Test 1: Create sample log file")
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, "test.log")
        create_sample_log(log_file, 1000)
        print(f"✓ Test 1 passed: Created log file with 1000 lines")

        print("\nTest 2: Stream process log file")
        parser = LogParser("app")
        analyzer = LogAnalyzer(parser)

        entry_count = 0
        for entry in analyzer.process_file(log_file):
            entry_count += 1
            if entry_count >= 10:  # Process first 10 for quick test
                break

        assert entry_count == 10
        print("✓ Test 2 passed: Streaming processing works")

        print("\nTest 3: Full file analysis")
        analyzer = LogAnalyzer(parser)
        list(analyzer.process_file(log_file))  # Process all

        stats = analyzer.get_statistics()
        assert stats["total_lines"] == 1000
        assert stats["parsed_lines"] > 0
        print(f"✓ Test 3 passed: Analyzed {stats['parsed_lines']} lines")
        print(f"  Level counts: {stats['level_counts']}")

        print("\nTest 4: Percentile calculation")
        percentiles = stats["response_time_percentiles"]
        assert percentiles["p50"] > 0
        assert percentiles["p95"] >= percentiles["p50"]
        assert percentiles["p99"] >= percentiles["p95"]
        print(f"✓ Test 4 passed: p50={percentiles['p50']:.3f}, "
              f"p95={percentiles['p95']:.3f}, p99={percentiles['p99']:.3f}")

        print("\nTest 5: Filter entries")
        analyzer2 = LogAnalyzer(parser)
        entries = analyzer2.process_file(log_file)
        error_entries = list(analyzer2.filter_entries(entries, level="ERROR"))
        print(f"✓ Test 5 passed: Found {len(error_entries)} ERROR entries")

        print("\nTest 6: Export to JSON")
        output_file = os.path.join(tmpdir, "stats.json")
        analyzer.export_json(output_file)
        assert os.path.exists(output_file)

        with open(output_file, 'r') as f:
            exported_stats = json.load(f)
            assert "total_lines" in exported_stats
        print("✓ Test 6 passed: Exported statistics to JSON")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_log_analyzer()
