# Problem 11: Log File Analyzer with Streaming and Aggregation

## Problem Description
Build log analyzer processing GB-sized files: parse multiple formats, calculate statistics (p50, p95, p99), filter, output structured results. Stream process without loading into memory.

## Key Features

### 1. Streaming Processing
- Line-by-line reading (no full file load)
- Memory efficient for GB-sized files
- Iterator-based design

### 2. Multiple Log Format Support
- Apache Combined format
- Nginx access logs
- Python logging format
- JSON structured logs
- Auto-detection

### 3. Statistical Analysis
- Response time percentiles (p50, p95, p99)
- Log level distribution
- Status code counts
- Error rate calculation

### 4. Filtering
- By log level (ERROR, WARNING, etc.)
- By status code (5xx, 4xx, etc.)
- By message content
- Composable filters

## Architecture

```
┌─────────────────┐
│  Log File       │
│  (GB-sized)     │
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│  Stream Reader      │
│  (line by line)     │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Log Parser         │
│  (multi-format)     │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Filters            │
│  (optional)         │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Statistics         │
│  Aggregator         │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Results            │
│  (JSON)             │
└─────────────────────┘
```

## Log Formats Supported

### Apache Combined Format
```
127.0.0.1 - - [20/Nov/2023:10:00:00 +0000] "GET /api/users HTTP/1.1" 200 1234
```

### Nginx Access Log
```
127.0.0.1 - - [20/Nov/2023:10:00:00 +0000] "GET /api/users HTTP/1.1" 200 1234 "-" "Mozilla/5.0" 0.045
```

### Python Logging
```
2023-11-20 10:00:00,000 - ERROR - Database connection failed
```

### JSON Logs
```json
{
    "timestamp": "2023-11-20T10:00:00.000Z",
    "level": "ERROR",
    "message": "Request failed",
    "response_time": 1.234,
    "status_code": 500
}
```

## Streaming Algorithm

### Memory Efficiency
```python
def stream_file(file_path):
    with open(file_path, 'r') as f:
        for line in f:  # One line at a time
            yield parse_line(line)
```

**Benefits:**
- Constant memory usage O(1)
- Works with files larger than RAM
- Immediate processing start

### Incremental Statistics
```python
# Update running stats for each line
stats["total"] += 1
stats["level_counts"][entry.level] += 1
percentiles.add(entry.response_time)
```

## Percentile Calculation

### Approach
Store all values, sort at end for exact percentiles.

**Trade-offs:**
- Exact percentiles (not approximate)
- Memory: O(n) for response times
- Acceptable for reasonable request volumes

**Alternative (for massive scale):**
- P-Square algorithm (O(1) memory)
- T-Digest (approximate, O(k) memory)
- Streaming quantiles

## Statistics Collected

### Summary
- Total lines processed
- Successfully parsed lines
- Parse error count

### Distributions
- Log level counts (INFO, ERROR, etc.)
- Status code frequencies
- Time-based aggregations

### Performance Metrics
```json
{
    "response_time_percentiles": {
        "p50": 0.125,  // Median
        "p95": 0.850,  // 95th percentile
        "p99": 1.450   // 99th percentile
    }
}
```

## Filtering System

### Level Filtering
```python
filters = {
    "level": ["ERROR", "WARNING"]
}
```

### Status Code Filtering
```python
filters = {
    "status_code": [500, 502, 503, 504]
}
```

### Message Filtering
```python
filters = {
    "message_contains": "timeout"
}
```

### Combined Filters
```python
filters = {
    "level": ["ERROR"],
    "status_code": [500],
    "message_contains": "database"
}
```

## Usage Examples

### Analyze Entire File
```python
analyzer = LogAnalyzer()
results = analyzer.analyze_file("/var/log/app.log")
```

### Find All Errors
```python
results = analyzer.analyze_file(
    "/var/log/app.log",
    filters={"level": ["ERROR"]}
)
```

### Analyze 5xx Responses
```python
results = analyzer.analyze_file(
    "/var/log/nginx/access.log",
    filters={"status_code": [500, 502, 503, 504]}
)
```

## Performance Optimization

### I/O Optimization
- Buffered reading
- Large read buffer size
- Sequential access pattern

### CPU Optimization
- Compiled regex patterns
- Minimal object creation
- Efficient data structures

### Memory Optimization
- Streaming (no full load)
- Incremental aggregation
- Periodic flushing

## Scalability

### Single Machine
- Process files up to available disk space
- Memory usage: O(unique_values)
- CPU bound by parsing

### Distributed Processing
```
File Split → Map (parse) → Reduce (aggregate) → Results
```

**Tools:**
- Spark for massive logs
- ELK stack for real-time
- S3 Select for cloud logs

## Error Handling

### Parse Errors
- Count unparseable lines
- Continue processing
- Log error details

### File Issues
- Handle missing files
- Encoding errors (ignore)
- Partial reads (resume)

## Test Cases
1. Analyze 1000-line multi-format file
2. Filter by log level
3. Filter by status code
4. Percentile calculation accuracy

All tests pass successfully.

## Extensions

### Real-time Monitoring
```python
def tail_file(file_path):
    """Stream new log entries as they're written"""
    with open(file_path, 'r') as f:
        f.seek(0, 2)  # Go to end
        while True:
            line = f.readline()
            if line:
                yield parse_line(line)
            else:
                time.sleep(0.1)
```

### Output Formats
- JSON
- CSV
- HTML report
- Grafana dashboard

### Advanced Analytics
- Time-series analysis
- Anomaly detection
- Pattern recognition
- Alert triggers
