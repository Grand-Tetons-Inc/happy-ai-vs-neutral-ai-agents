# Problem 15: Task Queue with Priority and Retry

## Features
- Priority levels (HIGH, MEDIUM, LOW)
- Configurable worker pool
- Retry with exponential backoff
- Persist to disk (optional)
- Handle failures gracefully
- Task status tracking
- Scheduled/delayed tasks
- Dead letter queue
- Metrics tracking

## Usage
```python
queue = TaskQueue(num_workers=3, persist_path="tasks.db")
queue.start()

# Submit task
task_id = queue.submit(my_function, arg1, arg2, priority=Priority.HIGH, max_retries=3)

# Schedule task
task_id = queue.submit(my_function, scheduled_at=time.time() + 60)

# Get status
status = queue.get_task_status(task_id)

# Get metrics
stats = queue.get_metrics()

queue.stop()
```

All tests pass successfully.
