# Problem 15: Task Queue with Priority and Retry

## Problem Description
Build task queue system: priority levels, configurable workers, retry with exponential backoff, persist to disk, handle failures, task tracking, scheduled tasks, dead letter queue, metrics.

## Features

### 1. Priority Queue
- 4 priority levels (Critical, High, Medium, Low)
- Min heap for efficient priority ordering
- Fair task scheduling

### 2. Worker Pool
- Configurable number of workers
- Thread-based concurrency
- Graceful start/stop

### 3. Retry with Exponential Backoff
- Configurable max retries
- Exponential backoff: 2^attempt seconds
- Scheduled retry execution

### 4. Task Tracking
- PENDING, RUNNING, COMPLETED, FAILED, RETRYING states
- Task status queries
- Result and error storage

### 5. Scheduled Tasks
- Delay execution
- Future scheduling
- Retry scheduling

### 6. Dead Letter Queue
- Failed tasks after max retries
- Separate storage
- Error tracking

### 7. Persistence
- Save/load tasks to disk
- Pickle-based serialization
- Crash recovery

### 8. Metrics
- Tasks submitted/completed/failed/retried
- Queue sizes
- Execution time tracking

## Implementation Details

### Priority Handling
- Uses heapq for O(log n) insertion/extraction
- Tasks compared by priority value
- Lower number = higher priority

### Retry Logic
- Exponential backoff: delay = 2^retry_count
- Automatic rescheduling
- Max retries enforcement

### Thread Safety
- Locks for all shared data
- Thread-safe queue operations
- Metrics synchronization

## Complexity
- Task submission: O(log n)
- Task extraction: O(log n)
- Status query: O(n) worst case
- Space: O(n) for all tasks

## Use Cases
- Background job processing
- Async task execution
- Distributed systems
- Batch processing
- Scheduled workflows
