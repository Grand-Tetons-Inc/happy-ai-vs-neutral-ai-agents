# Problem 11: Log File Analyzer with Streaming and Aggregation

## Problem Statement
Build log analyzer processing GB-sized files: parse multiple formats, calculate statistics (p50, p95, p99), filter, output structured results. Stream process without loading into memory.

## Key Requirements

### Memory Efficiency
- Stream processing line by line
- Don't load entire file into memory
- Handle files larger than RAM
- Chunk-based reading

### Multiple Format Support
- Apache/Nginx access logs
- JSON logs
- Standard application logs
- Extensible parser system

### Statistics
- Count by log level
- Count by status code
- Count by endpoint
- Request time percentiles (p50, p95, p99, p999)
- Min/max/average request times

### Filtering
- Filter by log level
- Filter by status code
- Filter by time range
- Custom filter functions

## Implementation Approach

### 1. Streaming Parser
```python
def stream_parse(file_path, chunk_size=8192):
    with open(file_path, 'r') as f:
        buffer = ""
        while chunk := f.read(chunk_size):
            buffer += chunk
            lines = buffer.split('\n')
            buffer = lines[-1]  # Keep incomplete line

            for line in lines[:-1]:
                yield parse_line(line)
```

**Benefits:**
- Constant memory usage
- Works with any file size
- Can stop early if needed

### 2. Parser Pattern
```python
class LogParser(ABC):
    def can_parse(line: str) -> bool: ...
    def parse(line: str) -> LogEntry: ...
```

**Chain of Responsibility:**
- Try each parser until one succeeds
- Easy to add new formats
- Modular and testable

### 3. Percentile Calculation

**For moderate datasets:**
- Collect all values
- Sort and calculate exact percentiles

**For huge datasets:**
- Use approximation algorithms
- T-Digest algorithm
- Count-Min Sketch
- Reservoir sampling

### 4. Top-N with Limited Memory
- Use min-heap of size N
- O(n log k) where k = N
- Constant memory regardless of input size

## Supported Log Formats

### Apache/Nginx Access Log
```
192.168.1.1 - - [01/Jan/2024:12:00:00 +0000] "GET /api/users HTTP/1.1" 200 1234 0.123
```

Extracted:
- IP address
- Timestamp
- HTTP method
- Endpoint
- Status code
- Response size
- Request time

### JSON Logs
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "message": "Request processed",
  "status_code": 200,
  "request_time": 0.123,
  "endpoint": "/api/users"
}
```

Extracted:
- All fields directly accessible
- Flexible schema

### Standard Application Logs
```
2024-01-01 12:00:00 INFO Processing request
```

Extracted:
- Timestamp
- Log level
- Message

## Performance Optimization

### I/O Optimization
- Read in chunks (8KB-64KB optimal)
- Use buffered I/O
- Consider memory-mapped files for random access

### Parsing Optimization
- Pre-compile regex patterns
- Use fast JSON library (ujson, orjson)
- Skip unnecessary parsing

### Memory Management
- Stream processing (don't accumulate)
- Use generators
- Release references promptly

### Parallel Processing
- Split large file into chunks
- Process chunks in parallel
- Merge results (MapReduce pattern)

```python
# Pseudo-code
chunks = split_file_into_chunks(file_path)
results = parallel_map(analyze_chunk, chunks)
final_stats = reduce(merge_stats, results)
```

## Use Cases

### 1. Error Analysis
Find all errors and warnings:
```python
errors = analyzer.analyze(
    file_path,
    filters=[lambda e: e.level in ['ERROR', 'WARNING']]
)
```

### 2. Performance Monitoring
Find slow requests:
```python
slow_requests = analyzer.filter_and_export(
    input_path,
    output_path,
    filters=[lambda e: e.request_time and e.request_time > 1.0]
)
```

### 3. Traffic Analysis
Top endpoints by request count:
```python
top_endpoints = analyzer.top_n(file_path, 'endpoint', n=20)
```

### 4. Error Rate by Endpoint
```python
for entry in analyzer.stream_parse(file_path):
    if entry.endpoint:
        total[entry.endpoint] += 1
        if entry.status_code >= 400:
            errors[entry.endpoint] += 1
```

## Advanced Features

### Time Series Analysis
- Group by time windows (1min, 5min, 1hour)
- Calculate request rate over time
- Detect traffic spikes

### Alerting
- Real-time processing of log stream
- Alert on error rate > threshold
- Alert on p99 latency > SLA

### Log Aggregation
- Combine logs from multiple sources
- Merge timelines
- Deduplicate

### Compression
- Read from gzipped files
- Write compressed output
- On-the-fly decompression

## Production Considerations

### Scale
- Use proper log aggregation system (ELK, Splunk, Datadog)
- Index logs for fast queries
- Use distributed processing (Spark, Flink)

### Real-Time
- Stream from log sources (tail -f, log shippers)
- Use message queues (Kafka)
- Process in real-time

### Storage
- Retention policies
- Archive old logs
- Compress inactive logs

### Security
- Sanitize sensitive data
- Access control
- Audit logging

## Testing Strategy

### Unit Tests
- Test each parser separately
- Test statistics calculations
- Test edge cases (empty files, malformed lines)

### Integration Tests
- Test with real log files
- Test with large files
- Test memory usage

### Performance Tests
- Benchmark parsing speed
- Measure memory usage
- Test with multi-GB files

## Implementation Notes

The provided solution includes:
- Stream processing with chunk-based reading
- Three log format parsers (Apache, JSON, Standard)
- Exact percentile calculation
- Filtering and aggregation
- Top-N calculation with heap
- Export filtered logs
- Sample log generation for testing

For production:
- Add more log format parsers
- Implement approximate percentile algorithms for huge datasets
- Add parallel processing
- Support compressed files
- Add real-time streaming mode
- Implement proper error handling
- Add progress reporting for large files
- Consider using proven tools (logstash, fluentd, vector)
