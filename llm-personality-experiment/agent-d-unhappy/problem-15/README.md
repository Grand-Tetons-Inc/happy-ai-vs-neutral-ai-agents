# Problem 15: Task Queue with Priority and Retry

## Problem Statement
Build task queue system: priority levels, configurable workers, retry with exponential backoff, persist to disk, handle failures, task tracking, scheduled tasks, dead letter queue, metrics.

## Key Features
- Priority-based task execution (HIGH, MEDIUM, LOW)
- Configurable worker pool
- Retry with exponential backoff and jitter
- Dead letter queue for failed tasks
- Scheduled task execution
- Task status tracking
- Comprehensive metrics
- Disk persistence (basic)

## Implementation provides:
- PriorityQueue for task ordering
- Worker thread pool
- Exponential backoff retry logic
- Dead letter queue for tasks exceeding max retries
- Background scheduler for delayed tasks
- Thread-safe metrics collection
- Task status tracking

For production: Use message broker (RabbitMQ, Redis, Celery), proper persistence, distributed workers, monitoring integration.
