"""
Task Queue with Priority and Retry
Priority levels, configurable workers, retry with exponential backoff,
persist to disk, handle failures, task tracking, scheduled tasks,
dead letter queue, metrics
"""

import time
import threading
import pickle
import random
from typing import Callable, Any, Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from queue import PriorityQueue, Empty
from pathlib import Path


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    DEAD_LETTER = "DEAD_LETTER"


class Priority(Enum):
    """Task priority levels"""
    HIGH = 1
    MEDIUM = 2
    LOW = 3


@dataclass
class Task:
    """Task to be executed"""
    id: str
    func: Callable
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    priority: Priority = Priority.MEDIUM
    max_retries: int = 3
    retry_count: int = 0
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    scheduled_for: Optional[datetime] = None
    result: Any = None
    error: Optional[str] = None

    def __lt__(self, other):
        """For priority queue comparison"""
        if self.priority.value != other.priority.value:
            return self.priority.value < other.priority.value
        return self.created_at < other.created_at


class TaskQueueMetrics:
    """Metrics for task queue"""

    def __init__(self):
        self.completed = 0
        self.failed = 0
        self.dead_letter = 0
        self.total_execution_time = 0.0
        self.lock = threading.Lock()

    def record_completion(self, execution_time: float):
        with self.lock:
            self.completed += 1
            self.total_execution_time += execution_time

    def record_failure(self):
        with self.lock:
            self.failed += 1

    def record_dead_letter(self):
        with self.lock:
            self.dead_letter += 1

    def get_metrics(self) -> Dict:
        with self.lock:
            avg_time = (self.total_execution_time / self.completed
                       if self.completed > 0 else 0)
            return {
                "completed": self.completed,
                "failed": self.failed,
                "dead_letter": self.dead_letter,
                "avg_execution_time": avg_time
            }


class TaskQueue:
    """
    Priority task queue with retry, persistence, and metrics
    """

    def __init__(
        self,
        num_workers: int = 5,
        persistence_file: Optional[str] = None
    ):
        self.num_workers = num_workers
        self.persistence_file = persistence_file

        # Priority queue for tasks
        self.queue: PriorityQueue = PriorityQueue()

        # Task tracking
        self.tasks: Dict[str, Task] = {}
        self.tasks_lock = threading.Lock()

        # Dead letter queue
        self.dead_letter: List[Task] = []
        self.dead_letter_lock = threading.Lock()

        # Workers
        self.workers: List[threading.Thread] = []
        self.stop_flag = threading.Event()

        # Metrics
        self.metrics = TaskQueueMetrics()

        # Scheduled tasks thread
        self.scheduler_thread: Optional[threading.Thread] = None

        # Load persisted tasks
        if self.persistence_file:
            self._load_tasks()

    def submit(
        self,
        task_id: str,
        func: Callable,
        *args,
        priority: Priority = Priority.MEDIUM,
        max_retries: int = 3,
        **kwargs
    ) -> str:
        """Submit a task to the queue"""
        task = Task(
            id=task_id,
            func=func,
            args=args,
            kwargs=kwargs,
            priority=priority,
            max_retries=max_retries
        )

        with self.tasks_lock:
            self.tasks[task_id] = task

        self.queue.put(task)
        self._persist_tasks()

        return task_id

    def schedule(
        self,
        task_id: str,
        func: Callable,
        scheduled_for: datetime,
        *args,
        **kwargs
    ) -> str:
        """Schedule a task for future execution"""
        task = Task(
            id=task_id,
            func=func,
            args=args,
            kwargs=kwargs,
            scheduled_for=scheduled_for,
            **kwargs
        )

        with self.tasks_lock:
            self.tasks[task_id] = task

        self._persist_tasks()
        return task_id

    def _worker(self):
        """Worker thread"""
        while not self.stop_flag.is_set():
            try:
                task = self.queue.get(timeout=1.0)
                self._execute_task(task)
                self.queue.task_done()
            except Empty:
                continue

    def _execute_task(self, task: Task):
        """Execute a single task with retry logic"""
        task.status = TaskStatus.RUNNING

        start_time = time.time()

        try:
            # Execute task function
            result = task.func(*task.args, **task.kwargs)
            task.result = result
            task.status = TaskStatus.COMPLETED

            execution_time = time.time() - start_time
            self.metrics.record_completion(execution_time)

            self._persist_tasks()

        except Exception as e:
            task.error = str(e)
            task.retry_count += 1

            if task.retry_count <= task.max_retries:
                # Retry with exponential backoff
                task.status = TaskStatus.PENDING
                delay = self._calculate_retry_delay(task.retry_count)

                print(f"[Queue] Task {task.id} failed, retry {task.retry_count} "
                      f"in {delay:.1f}s: {e}")

                # Schedule retry
                time.sleep(delay)
                self.queue.put(task)
                self.metrics.record_failure()
            else:
                # Max retries exceeded, move to dead letter queue
                task.status = TaskStatus.DEAD_LETTER
                with self.dead_letter_lock:
                    self.dead_letter.append(task)

                self.metrics.record_dead_letter()
                print(f"[Queue] Task {task.id} moved to dead letter queue after "
                      f"{task.retry_count} retries")

            self._persist_tasks()

    def _calculate_retry_delay(self, retry_count: int) -> float:
        """Calculate retry delay with exponential backoff"""
        base_delay = 1.0
        max_delay = 60.0
        delay = min(base_delay * (2 ** (retry_count - 1)), max_delay)
        # Add jitter
        delay *= (0.5 + random.random() * 0.5)
        return delay

    def _scheduler(self):
        """Background thread to move scheduled tasks to queue"""
        while not self.stop_flag.is_set():
            now = datetime.now()

            with self.tasks_lock:
                for task in list(self.tasks.values()):
                    if (task.scheduled_for and
                        task.status == TaskStatus.PENDING and
                        task.scheduled_for <= now):
                        task.scheduled_for = None
                        self.queue.put(task)

            time.sleep(1.0)

    def start(self):
        """Start worker threads"""
        # Start workers
        for i in range(self.num_workers):
            worker = threading.Thread(
                target=self._worker,
                name=f"Worker-{i}"
            )
            worker.start()
            self.workers.append(worker)

        # Start scheduler
        self.scheduler_thread = threading.Thread(
            target=self._scheduler,
            name="Scheduler"
        )
        self.scheduler_thread.start()

        print(f"[Queue] Started with {self.num_workers} workers")

    def stop(self, wait: bool = True):
        """Stop worker threads"""
        print("[Queue] Stopping...")
        self.stop_flag.set()

        if wait:
            # Wait for queue to empty
            self.queue.join()

        # Stop workers
        for worker in self.workers:
            worker.join()

        if self.scheduler_thread:
            self.scheduler_thread.join()

        self._persist_tasks()
        print("[Queue] Stopped")

    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get task status"""
        with self.tasks_lock:
            task = self.tasks.get(task_id)
            if not task:
                return None

            return {
                "id": task.id,
                "status": task.status.value,
                "retry_count": task.retry_count,
                "result": task.result,
                "error": task.error,
                "created_at": task.created_at.isoformat()
            }

    def get_dead_letter_queue(self) -> List[Dict]:
        """Get dead letter queue contents"""
        with self.dead_letter_lock:
            return [
                {
                    "id": task.id,
                    "error": task.error,
                    "retry_count": task.retry_count
                }
                for task in self.dead_letter
            ]

    def get_metrics(self) -> Dict:
        """Get queue metrics"""
        return self.metrics.get_metrics()

    def _persist_tasks(self):
        """Persist tasks to disk"""
        if not self.persistence_file:
            return

        with self.tasks_lock:
            # Only persist task metadata (not func)
            persistable_data = {
                task_id: {
                    "id": task.id,
                    "status": task.status.value,
                    "retry_count": task.retry_count,
                    "result": task.result,
                    "error": task.error
                }
                for task_id, task in self.tasks.items()
            }

            with open(self.persistence_file, 'wb') as f:
                pickle.dump(persistable_data, f)

    def _load_tasks(self):
        """Load persisted tasks from disk"""
        if not self.persistence_file or not Path(self.persistence_file).exists():
            return

        try:
            with open(self.persistence_file, 'rb') as f:
                data = pickle.load(f)
                print(f"[Queue] Loaded {len(data)} persisted tasks")
        except Exception as e:
            print(f"[Queue] Failed to load persisted tasks: {e}")


def test_task_queue():
    """Test task queue"""
    print("Testing Task Queue with Priority and Retry...")
    print("=" * 60)

    # Test functions
    def successful_task(x):
        time.sleep(0.1)
        return x * 2

    def failing_task():
        raise Exception("Task failed")

    # Test 1: Basic task execution
    print("\n--- Test 1: Basic Task Execution ---")
    queue = TaskQueue(num_workers=3)
    queue.start()

    queue.submit("task1", successful_task, 5)
    queue.submit("task2", successful_task, 10)

    time.sleep(0.5)

    status1 = queue.get_task_status("task1")
    status2 = queue.get_task_status("task2")

    assert status1["status"] == "COMPLETED", "Task 1 should complete"
    assert status1["result"] == 10, "Task 1 result incorrect"
    assert status2["result"] == 20, "Task 2 result incorrect"

    print("✓ Tasks executed successfully")

    # Test 2: Priority ordering
    print("\n--- Test 2: Priority Ordering ---")
    results = []

    def record_task(name):
        results.append(name)
        time.sleep(0.05)

    queue.submit("low1", record_task, "low1", priority=Priority.LOW)
    queue.submit("high1", record_task, "high1", priority=Priority.HIGH)
    queue.submit("medium1", record_task, "medium1", priority=Priority.MEDIUM)
    queue.submit("high2", record_task, "high2", priority=Priority.HIGH)

    time.sleep(0.5)
    # High priority should execute first
    assert results[0] in ["high1", "high2"], "High priority should execute first"
    print(f"✓ Execution order: {results}")

    # Test 3: Retry logic
    print("\n--- Test 3: Retry Logic ---")
    queue.submit("failing", failing_task, max_retries=2)
    time.sleep(3.5)  # Wait for retries

    status = queue.get_task_status("failing")
    assert status["status"] == "DEAD_LETTER", "Should be in dead letter queue"
    assert status["retry_count"] == 3, "Should have 3 retries"

    dlq = queue.get_dead_letter_queue()
    assert len(dlq) == 1, "Should have 1 task in DLQ"
    print("✓ Retry and dead letter queue working")

    # Test 4: Metrics
    print("\n--- Test 4: Metrics ---")
    metrics = queue.get_metrics()
    print(f"Metrics: {metrics}")
    assert metrics["completed"] > 0, "Should have completed tasks"
    assert metrics["dead_letter"] == 1, "Should have 1 dead letter task"
    print("✓ Metrics tracked")

    # Test 5: Scheduled tasks
    print("\n--- Test 5: Scheduled Tasks ---")
    future = datetime.now() + timedelta(seconds=1.5)
    queue.schedule("scheduled", successful_task, future, 42)

    status = queue.get_task_status("scheduled")
    assert status["status"] == "PENDING", "Should be pending"

    time.sleep(3.0)  # Wait longer for scheduled task to execute

    status = queue.get_task_status("scheduled")
    assert status["status"] == "COMPLETED", "Should be completed"
    assert status["result"] == 84, "Result should be 84"
    print("✓ Scheduled tasks working")

    queue.stop()

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_task_queue()
