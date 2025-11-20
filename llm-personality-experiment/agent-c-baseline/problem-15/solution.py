"""
Task Queue with Priority and Retry
Build task queue system with priority, retry, persistence, and metrics
"""

import time
import threading
import heapq
import pickle
from typing import Callable, Any, Dict, Optional, List
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import random


class TaskStatus(Enum):
    """Task status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    DEAD_LETTER = "dead_letter"


class Priority(Enum):
    """Task priority levels"""
    HIGH = 1
    MEDIUM = 2
    LOW = 3


@dataclass(order=True)
class Task:
    """Task representation"""
    priority: int = field(compare=True)
    task_id: str = field(compare=False)
    func: Callable = field(compare=False, repr=False)
    args: tuple = field(default_factory=tuple, compare=False)
    kwargs: dict = field(default_factory=dict, compare=False)
    max_retries: int = field(default=3, compare=False)
    retry_count: int = field(default=0, compare=False)
    status: TaskStatus = field(default=TaskStatus.PENDING, compare=False)
    created_at: float = field(default_factory=time.time, compare=False)
    scheduled_at: Optional[float] = field(default=None, compare=False)
    error: Optional[str] = field(default=None, compare=False)


class TaskMetrics:
    """Task queue metrics"""

    def __init__(self):
        self.tasks_submitted = 0
        self.tasks_completed = 0
        self.tasks_failed = 0
        self.tasks_retried = 0
        self.total_execution_time = 0.0
        self.lock = threading.Lock()

    def record_submit(self):
        with self.lock:
            self.tasks_submitted += 1

    def record_complete(self, execution_time: float):
        with self.lock:
            self.tasks_completed += 1
            self.total_execution_time += execution_time

    def record_failure(self):
        with self.lock:
            self.tasks_failed += 1

    def record_retry(self):
        with self.lock:
            self.tasks_retried += 1

    def get_stats(self) -> Dict:
        with self.lock:
            avg_time = (
                self.total_execution_time / self.tasks_completed
                if self.tasks_completed > 0
                else 0
            )
            return {
                "submitted": self.tasks_submitted,
                "completed": self.tasks_completed,
                "failed": self.tasks_failed,
                "retried": self.tasks_retried,
                "avg_execution_time": avg_time,
            }


class TaskQueue:
    """
    Task queue with priority and retry
    """

    def __init__(
        self,
        num_workers: int = 3,
        persist_path: Optional[str] = None
    ):
        self.num_workers = num_workers
        self.persist_path = persist_path

        self.queue: List[Task] = []
        self.scheduled_tasks: List[Task] = []
        self.dead_letter_queue: List[Task] = []
        self.tasks: Dict[str, Task] = {}

        self.metrics = TaskMetrics()
        self.lock = threading.Lock()
        self.condition = threading.Condition(self.lock)

        self.running = False
        self.workers: List[threading.Thread] = []

        # Load persisted tasks
        if persist_path:
            self._load_tasks()

    def submit(
        self,
        func: Callable,
        *args,
        priority: Priority = Priority.MEDIUM,
        max_retries: int = 3,
        scheduled_at: Optional[float] = None,
        task_id: Optional[str] = None,
        **kwargs
    ) -> str:
        """Submit task to queue"""
        if task_id is None:
            task_id = f"task_{int(time.time() * 1000)}_{random.randint(1000, 9999)}"

        task = Task(
            priority=priority.value,
            task_id=task_id,
            func=func,
            args=args,
            kwargs=kwargs,
            max_retries=max_retries,
            scheduled_at=scheduled_at
        )

        with self.condition:
            self.tasks[task_id] = task

            if scheduled_at and scheduled_at > time.time():
                heapq.heappush(self.scheduled_tasks, (scheduled_at, task))
            else:
                heapq.heappush(self.queue, task)
                self.condition.notify()

            self.metrics.record_submit()

        self._persist()
        return task_id

    def start(self):
        """Start worker threads"""
        self.running = True

        # Start workers
        for i in range(self.num_workers):
            worker = threading.Thread(target=self._worker, args=(i,))
            worker.daemon = True
            worker.start()
            self.workers.append(worker)

        # Start scheduler thread
        scheduler = threading.Thread(target=self._scheduler)
        scheduler.daemon = True
        scheduler.start()
        self.workers.append(scheduler)

    def stop(self):
        """Stop all workers"""
        self.running = False
        with self.condition:
            self.condition.notify_all()

        for worker in self.workers:
            worker.join(timeout=1.0)

        self._persist()

    def _worker(self, worker_id: int):
        """Worker thread"""
        while self.running:
            task = None

            with self.condition:
                while self.running and not self.queue:
                    self.condition.wait(timeout=0.5)

                if not self.running:
                    break

                if self.queue:
                    task = heapq.heappop(self.queue)

            if task:
                self._execute_task(task, worker_id)

    def _scheduler(self):
        """Scheduler for delayed tasks"""
        while self.running:
            current_time = time.time()

            with self.condition:
                # Move ready scheduled tasks to main queue
                while self.scheduled_tasks:
                    scheduled_time, task = self.scheduled_tasks[0]
                    if scheduled_time <= current_time:
                        heapq.heappop(self.scheduled_tasks)
                        heapq.heappush(self.queue, task)
                        self.condition.notify()
                    else:
                        break

            time.sleep(0.1)

    def _execute_task(self, task: Task, worker_id: int):
        """Execute a task"""
        task.status = TaskStatus.RUNNING
        start_time = time.time()

        try:
            result = task.func(*task.args, **task.kwargs)
            task.status = TaskStatus.COMPLETED

            execution_time = time.time() - start_time
            self.metrics.record_complete(execution_time)

            self._persist()

        except Exception as e:
            task.error = str(e)
            task.retry_count += 1

            if task.retry_count <= task.max_retries:
                # Retry with exponential backoff
                task.status = TaskStatus.PENDING
                delay = min(0.1 * (2 ** task.retry_count), 10.0)

                with self.condition:
                    task.scheduled_at = time.time() + delay
                    heapq.heappush(self.scheduled_tasks, (task.scheduled_at, task))
                    self.metrics.record_retry()

            else:
                # Move to dead letter queue
                task.status = TaskStatus.DEAD_LETTER
                self.dead_letter_queue.append(task)
                self.metrics.record_failure()

            self._persist()

    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get status of a task"""
        with self.lock:
            task = self.tasks.get(task_id)
            return task.status if task else None

    def get_metrics(self) -> Dict:
        """Get queue metrics"""
        return self.metrics.get_stats()

    def get_dead_letter_queue(self) -> List[Task]:
        """Get tasks in dead letter queue"""
        with self.lock:
            return list(self.dead_letter_queue)

    def _persist(self):
        """Persist tasks to disk"""
        if not self.persist_path:
            return

        try:
            with open(self.persist_path, 'wb') as f:
                data = {
                    "tasks": self.tasks,
                    "queue": self.queue,
                    "scheduled": self.scheduled_tasks,
                    "dead_letter": self.dead_letter_queue
                }
                pickle.dump(data, f)
        except Exception as e:
            print(f"Failed to persist tasks: {e}")

    def _load_tasks(self):
        """Load persisted tasks"""
        if not self.persist_path:
            return

        try:
            with open(self.persist_path, 'rb') as f:
                data = pickle.load(f)
                self.tasks = data.get("tasks", {})
                self.queue = data.get("queue", [])
                self.scheduled_tasks = data.get("scheduled", [])
                self.dead_letter_queue = data.get("dead_letter", [])
        except (FileNotFoundError, EOFError):
            pass
        except Exception as e:
            print(f"Failed to load tasks: {e}")


def test_task_queue():
    """Test task queue"""
    print("=== Task Queue Test ===\n")

    print("Test 1: Basic task execution")
    print("-" * 50)
    queue = TaskQueue(num_workers=2)
    queue.start()

    results = []

    def simple_task(x):
        results.append(x)
        return x * 2

    task_id = queue.submit(simple_task, 42)
    time.sleep(0.5)

    assert len(results) == 1
    assert results[0] == 42
    assert queue.get_task_status(task_id) == TaskStatus.COMPLETED
    print("✓ Task executed\n")

    print("Test 2: Priority ordering")
    print("-" * 50)
    execution_order = []

    def track_task(name):
        execution_order.append(name)

    queue.submit(track_task, "low", priority=Priority.LOW)
    queue.submit(track_task, "high", priority=Priority.HIGH)
    queue.submit(track_task, "medium", priority=Priority.MEDIUM)

    time.sleep(0.5)

    # High priority should execute first
    assert execution_order[0] == "high"
    print(f"✓ Execution order: {execution_order}\n")

    print("Test 3: Retry on failure")
    print("-" * 50)
    attempt_count = [0]

    def failing_task():
        attempt_count[0] += 1
        if attempt_count[0] < 3:
            raise Exception("Temporary failure")
        return "success"

    task_id = queue.submit(failing_task, max_retries=3)
    time.sleep(2.0)  # Wait for retries

    assert attempt_count[0] >= 2
    print(f"✓ Retried {attempt_count[0]} times\n")

    print("Test 4: Dead letter queue")
    print("-" * 50)

    def always_fails():
        raise Exception("Always fails")

    task_id = queue.submit(always_fails, max_retries=2)
    time.sleep(1.5)

    dead_letter = queue.get_dead_letter_queue()
    assert len(dead_letter) > 0
    print(f"✓ Dead letter queue has {len(dead_letter)} task(s)\n")

    print("Test 5: Scheduled tasks")
    print("-" * 50)
    scheduled_results = []

    def scheduled_task(msg):
        scheduled_results.append((msg, time.time()))

    # Schedule task 1 second in future
    future_time = time.time() + 1.0
    queue.submit(scheduled_task, "scheduled", scheduled_at=future_time)

    time.sleep(0.5)
    assert len(scheduled_results) == 0  # Should not execute yet

    time.sleep(1.0)
    assert len(scheduled_results) == 1  # Should execute now
    print("✓ Scheduled task executed\n")

    print("Test 6: Metrics")
    print("-" * 50)
    stats = queue.get_metrics()
    print(f"Metrics: {stats}")
    assert stats["submitted"] > 0
    assert stats["completed"] > 0
    print("✓ Metrics tracked\n")

    queue.stop()
    print("All tests passed!")


if __name__ == "__main__":
    test_task_queue()
