# Agent #3: Practical Real-World Programming Challenges

## Overview
This document contains 8 medium-to-difficult programming challenges that emphasize practical, real-world software engineering skills. These problems focus on parsing, data transformation, API design, concurrency, and code organization.

---

## Problem 1: Log File Analyzer with Streaming and Aggregation

### Problem Statement
Build a log file analyzer that can process large server log files (potentially GB-sized) in real-time. The analyzer should:
- Parse common log formats (Apache, Nginx, JSON logs)
- Stream process files without loading entirely into memory
- Calculate statistics: request counts per endpoint, error rates, response time percentiles (p50, p95, p99)
- Support filtering by time range, status code, or endpoint pattern
- Output results in JSON, CSV, or human-readable format
- Handle malformed log lines gracefully

### Difficulty Level
**Medium-Difficult**

### Real-World Context
Every production system generates logs. DevOps engineers and SREs need to analyze these logs to identify issues, performance bottlenecks, and usage patterns. Commercial solutions like Splunk and ELK stack exist, but teams often need custom analyzers for specific requirements or cost constraints.

### Why This Tests Practical Coding Ability
- **I/O Efficiency**: Requires streaming processing for memory efficiency
- **Parsing Robustness**: Must handle varied and malformed input gracefully
- **Algorithm Design**: Computing percentiles on streaming data requires careful algorithm selection
- **Error Handling**: Real-world data is messy; code must be defensive
- **API Design**: Clear interface for different output formats and filters

### Key Concepts Tested
- Stream processing and memory management
- Regular expressions and string parsing
- Statistical algorithms (streaming percentiles)
- File I/O optimization
- Error handling and edge cases
- Clean code organization and separation of concerns

---

## Problem 2: Rate-Limited API Client with Retry Logic

### Problem Statement
Implement a robust HTTP API client library that:
- Respects rate limits (e.g., 100 requests per minute, 10 concurrent connections)
- Automatically retries failed requests with exponential backoff
- Handles different HTTP status codes appropriately (429 rate limit, 503 service unavailable, etc.)
- Supports request batching when API allows it
- Provides clear error messages and logging
- Thread-safe for concurrent use
- Includes request timeout handling
- Tracks and reports metrics (success rate, average latency, retry count)

### Difficulty Level
**Medium-Difficult**

### Real-World Context
Modern applications constantly interact with third-party APIs (payment processors, cloud services, social media platforms). These APIs have rate limits and can be unreliable. A production-grade client must handle these constraints gracefully to prevent data loss and service disruptions.

### Why This Tests Practical Coding Ability
- **Concurrency Control**: Managing rate limits across concurrent requests
- **State Management**: Tracking request state across retries
- **Time-Based Logic**: Implementing sliding windows and exponential backoff
- **Error Classification**: Different errors require different handling strategies
- **Production Readiness**: Must be reliable enough for production use

### Key Concepts Tested
- Concurrency and thread safety
- Rate limiting algorithms (token bucket, sliding window)
- Retry strategies and exponential backoff
- HTTP protocol understanding
- Asynchronous programming patterns
- Resource management (connection pools)
- Instrumentation and observability

---

## Problem 3: Database Migration Tool

### Problem Statement
Create a database migration tool that:
- Reads migration files in a specific directory (numbered or timestamped)
- Tracks which migrations have been applied (using a migrations table)
- Applies pending migrations in order
- Supports rollback of the last migration
- Handles migrations in transactions where possible
- Validates migration files before applying
- Generates migration file templates
- Supports both SQL and programmatic migrations
- Provides dry-run mode to preview changes
- Works with at least one database (PostgreSQL, MySQL, or SQLite)

### Difficulty Level
**Medium-Difficult**

### Real-World Context
Database schema evolution is a critical part of application development. Tools like Flyway, Liquibase, and Alembic are essential in production environments. Understanding how these tools work internally is valuable for any backend engineer.

### Why This Tests Practical Coding Ability
- **State Management**: Tracking migration state reliably
- **Transaction Handling**: Understanding database transactions and rollback
- **File System Operations**: Reading, sorting, and validating files
- **SQL Generation**: Creating DDL statements programmatically
- **Error Recovery**: What happens when a migration fails halfway?
- **User Interface**: CLI design for developer experience

### Key Concepts Tested
- Database connectivity and transactions
- File system operations and path handling
- Ordering and dependency management
- Error handling and rollback strategies
- CLI argument parsing and user interaction
- Idempotency and state management
- SQL understanding

---

## Problem 4: Concurrent Web Scraper with Politeness

### Problem Statement
Build a web scraping framework that:
- Crawls websites starting from seed URLs
- Extracts data based on CSS selectors or XPath
- Follows links up to a specified depth
- Respects robots.txt and crawl-delay directives
- Implements polite crawling (rate limiting per domain)
- Handles concurrent requests efficiently (worker pool pattern)
- Deduplicates URLs to avoid re-crawling
- Handles redirects, timeouts, and errors gracefully
- Saves extracted data in structured format (JSON, CSV, database)
- Provides progress tracking and statistics

### Difficulty Level
**Difficult**

### Real-World Context
Web scraping is used for price monitoring, content aggregation, research, and competitive analysis. Production scrapers must be efficient (concurrent) yet polite (respecting server resources and terms of service). This mirrors challenges in building distributed systems.

### Why This Tests Practical Coding Ability
- **Concurrent Programming**: Managing worker pools and shared state
- **Network Programming**: HTTP handling, redirects, timeouts
- **HTML Parsing**: Extracting structured data from semi-structured input
- **Rate Limiting**: Per-domain rate limiting with multiple workers
- **URL Normalization**: Preventing duplicate crawls
- **Ethical Considerations**: Respecting robots.txt and server resources

### Key Concepts Tested
- Concurrency patterns (worker pools, channels/queues)
- HTTP client implementation
- HTML/XML parsing
- URL handling and normalization
- Rate limiting and throttling
- Set operations and deduplication
- Robots.txt parsing
- Progress tracking and observability

---

## Problem 5: Configuration File Parser with Validation and Merging

### Problem Statement
Implement a configuration management system that:
- Parses multiple configuration formats (JSON, YAML, TOML, environment variables)
- Merges configurations from multiple sources with precedence rules
- Validates configuration against a schema
- Supports nested configuration structures
- Handles environment variable substitution (e.g., `${DB_HOST}`)
- Provides type coercion (strings to integers, booleans, etc.)
- Reports clear error messages for invalid configurations
- Supports default values
- Allows querying nested values with dot notation (e.g., `database.host`)
- Optionally supports hot-reloading when files change

### Difficulty Level
**Medium**

### Real-World Context
Applications need flexible configuration management for different environments (dev, staging, production). The 12-factor app methodology emphasizes configuration through environment variables, but real apps often need more sophisticated configuration merging and validation.

### Why This Tests Practical Coding Ability
- **Parsing Multiple Formats**: Understanding different serialization formats
- **Data Structure Design**: Representing hierarchical configuration
- **Validation Logic**: Implementing schema validation
- **Precedence Rules**: Complex merging logic with clear semantics
- **Error Messages**: Making configuration errors easy to diagnose
- **API Design**: Clean interface for accessing configuration

### Key Concepts Tested
- File parsing (JSON, YAML, TOML)
- Tree/graph data structures for nested config
- Schema validation
- Regular expressions for variable substitution
- Type coercion and conversion
- Error handling and reporting
- File watching (for hot-reload)
- Precedence and merging algorithms

---

## Problem 6: Task Queue with Priority and Retry

### Problem Statement
Build a task queue system that:
- Accepts tasks with payloads and priority levels
- Processes tasks with configurable number of workers
- Supports task priorities (high, medium, low)
- Implements retry logic with exponential backoff for failed tasks
- Persists tasks to disk/database for durability
- Handles worker failures gracefully
- Provides task status tracking (pending, running, completed, failed)
- Supports delayed/scheduled tasks (run at specific time)
- Implements dead letter queue for repeatedly failed tasks
- Provides metrics and monitoring (queue depth, processing rate, failure rate)
- Thread-safe and can run in distributed environment

### Difficulty Level
**Difficult**

### Real-World Context
Background job processing is essential for web applications. Systems like Celery, Sidekiq, and Bull handle email sending, report generation, image processing, and other asynchronous tasks. Understanding task queue internals is crucial for building scalable systems.

### Why This Tests Practical Coding Ability
- **Concurrency**: Multiple workers processing tasks concurrently
- **Priority Queues**: Implementing efficient priority-based scheduling
- **Persistence**: Ensuring task durability across crashes
- **State Machine**: Task lifecycle management
- **Error Handling**: Retry logic and failure recovery
- **Distributed Systems**: Thinking about coordination and race conditions

### Key Concepts Tested
- Priority queue data structures (heaps)
- Concurrency and thread safety
- Producer-consumer patterns
- Database/file-based persistence
- State machines and workflow management
- Exponential backoff algorithms
- Time-based scheduling
- Distributed locking (for advanced implementations)
- Metrics and instrumentation

---

## Problem 7: CSV/JSON Data Pipeline with Transformations

### Problem Statement
Create a data processing pipeline that:
- Reads data from CSV, JSON, or SQL database sources
- Applies a series of transformations:
  - Filtering rows based on conditions
  - Mapping/transforming columns (type conversion, string operations)
  - Aggregating data (group by, sum, average, count)
  - Joining multiple data sources
  - Deduplicating records
- Validates data quality (null checks, format validation, range checks)
- Handles errors and records invalid data separately
- Writes output to CSV, JSON, or database
- Supports streaming for large datasets
- Provides progress reporting and statistics
- Allows pipeline definition via configuration or DSL

### Difficulty Level
**Medium-Difficult**

### Real-World Context
ETL (Extract, Transform, Load) pipelines are fundamental in data engineering. Tools like Apache Spark, Airflow, and dbt are built on these concepts. Every company with data needs to clean, transform, and move data between systems.

### Why This Tests Practical Coding Ability
- **Pipeline Architecture**: Building composable transformation stages
- **Data Modeling**: Representing heterogeneous data uniformly
- **Memory Efficiency**: Streaming large datasets
- **Error Handling**: Graceful degradation and error reporting
- **API Design**: Fluent interfaces for transformation chains
- **Performance**: Optimization for large datasets

### Key Concepts Tested
- Iterator/generator patterns for streaming
- Functional programming (map, filter, reduce)
- Data structure design
- CSV and JSON parsing
- SQL query generation
- Type systems and validation
- Pipeline/chain of responsibility pattern
- Memory management
- Error collection and reporting

---

## Problem 8: Multi-Format Document Converter API

### Problem Statement
Develop a document conversion API service that:
- Converts between multiple formats: Markdown, HTML, PDF, plain text, JSON
- Exposes REST API endpoints for conversion requests
- Handles file uploads and returns converted files
- Supports both synchronous and asynchronous conversion
- For async: provides job IDs, status checking, and result retrieval
- Implements request queuing to handle load
- Supports conversion options (e.g., PDF page size, HTML styling, Markdown flavor)
- Validates input files (size limits, format verification)
- Includes rate limiting per API key
- Provides clear error messages for unsupported conversions
- Logs requests and tracks usage metrics
- Includes health check and metrics endpoints

### Difficulty Level
**Difficult**

### Real-World Context
Document conversion services are widely used in content management systems, documentation platforms, and publishing workflows. Services like Pandoc, CloudConvert, and various PDF APIs demonstrate the market need. This problem combines API design, file handling, and async processing.

### Why This Tests Practical Coding Ability
- **API Design**: RESTful interface design and versioning
- **File Handling**: Upload, validation, temporary storage, cleanup
- **Format Parsing**: Working with different document formats
- **Async Patterns**: Long-running operations in web services
- **Resource Management**: Handling CPU-intensive conversions
- **Production Concerns**: Rate limiting, logging, monitoring
- **Error Handling**: Many edge cases with file formats

### Key Concepts Tested
- REST API design and HTTP protocol
- File I/O and temporary file management
- Async/background job processing
- Document format parsing and generation
- Queue management and work distribution
- Authentication and rate limiting
- Resource cleanup and garbage collection
- API documentation and contracts
- Request validation and error handling
- Service instrumentation

---

## Summary

These 8 problems cover essential practical programming skills:

1. **Log File Analyzer** - Stream processing, parsing, statistics
2. **Rate-Limited API Client** - Concurrency, retry logic, rate limiting
3. **Database Migration Tool** - Database operations, state management
4. **Concurrent Web Scraper** - Worker pools, politeness, HTML parsing
5. **Configuration Parser** - Multi-format parsing, validation, merging
6. **Task Queue System** - Priority queues, persistence, distributed systems
7. **Data Pipeline** - ETL operations, transformations, streaming
8. **Document Converter API** - REST API, file handling, async processing

Each problem is:
- Directly applicable to real software engineering work
- Testable with clear success criteria
- Scalable in complexity (can be extended with additional features)
- Representative of challenges in production systems

These problems effectively distinguish candidates who can build production-ready, maintainable code from those who only solve algorithmic puzzles.
