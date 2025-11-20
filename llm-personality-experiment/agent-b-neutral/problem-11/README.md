# Problem 11: Log File Analyzer with Streaming and Aggregation

## Problem Description
Build log analyzer processing GB-sized files: parse multiple formats, calculate statistics (p50, p95, p99), filter, output structured results. Stream process without loading into memory.

## Features

### 1. Streaming Processing
- Line-by-line processing
- Memory efficient for large files
- Generator-based iteration

### 2. Multiple Format Support
- Apache log format
- Nginx log format
- Application log format
- Extensible pattern system

### 3. Statistics Calculation
- Response time percentiles (p50, p95, p99)
- Log level counts
- Status code distribution
- Error tracking

### 4. Filtering
- By log level
- By response time threshold
- By status code
- Chainable filters

### 5. Export
- JSON output format
- Structured statistics
- Recent errors included

## Algorithms

### Streaming Percentile Calculation
- Uses bounded min-heap
- Maintains approximate percentiles
- O(log n) insertion
- O(1) space (bounded)

### Pattern Matching
- Regex-based parsing
- Named capture groups
- Multiple format templates

## Complexity

### Streaming Processing:
- Time: O(n) where n = number of lines
- Space: O(1) - constant memory regardless of file size

### Percentile Calculation:
- Time: O(log k) per value where k = max_size
- Space: O(k) bounded heap

## Use Cases
- Production log analysis
- Performance monitoring
- Error detection
- Traffic pattern analysis
- Debugging investigations
