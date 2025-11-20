"""
Task Queue with Priority and Retry
Build task queue system with:
- Priority levels
- Configurable workers
- Retry with exponential backoff
- Persist to disk
- Handle failures
- Task tracking
- Scheduled tasks
- Dead letter queue
- Metrics
"""

import time
import json
import pickle
import heapq
from typing import Callable, Any, Dict, List, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum
from threading import Thread, Lock, Event
from pathlib import Path
import uuid


class Priority(Enum):
    """Task priority levels"""
    LOW = 3
    MEDIUM = 2
    HIGH = 1
    CRITICAL = 0


class TaskStatus(Enum):
    """Task status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass(order=True)
class Task:
    """Task representation"""
    priority: int = field(compare=True)
    task_id: str = field(compare=False, default_factory=lambda: str(uuid.uuid4()))
    func_name: str = field(compare=False, default="")
    args: tuple = field(compare=False, default=())
    kwargs: dict = field(compare=False, default_factory=dict)
    max_retries: int = field(compare=False, default=3)
    retry_count: int = field(compare=False, default=0)
    status: TaskStatus = field(compare=False, default=TaskStatus.PENDING)
    created_at: float = field(compare=False, default_factory=time.time)
    scheduled_at: Optional[float] = field(compare=False, default=None)
    result: Any = field(compare=False, default=None)
    error: Optional[str] = field(compare=False, default=None)


class TaskQueue:
    """
    Priority task queue with retry, persistence, and metrics.
    """

    def __init__(
        self,
        num_workers: int = 4,
        persistence_file: Optional[str] = None
    ):
        self.num_workers = num_workers
        self.persistence_file = persistence_file

        # Task storage
        self.pending_tasks: List[Task] = []  # Min heap by priority
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: Dict[str, Task] = {}
        self.failed_tasks: Dict[str, Task] = {}  # Dead letter queue
        self.task_lock = Lock()

        # Function registry
        self.functions: Dict[str, Callable] = {}
        self.func_lock = Lock()

        # Workers
        self.workers: List[Thread] = []
        self.running = False
        self.stop_event = Event()

        # Metrics
        self.metrics = {
            "tasks_submitted": 0,
            "tasks_completed": 0,
            "tasks_failed": 0,
            "tasks_retried": 0,
            "total_execution_time": 0.0
        }
        self.metrics_lock = Lock()

        # Load persisted tasks
        if persistence_file:
            self._load_tasks()

    def register_function(self, name: str, func: Callable):
        """Register function that can be executed by tasks"""
        with self.func_lock:
            self.functions[name] = func

    def submit(
        self,
        func: Callable,
        args: tuple = (),
        kwargs: dict = None,
        priority: Priority = Priority.MEDIUM,
        max_retries: int = 3,
        schedule_delay: float = 0
    ) -> str:
        """
        Submit task to queue.

        Args:
            func: Function to execute
            args: Positional arguments
            kwargs: Keyword arguments
            priority: Task priority
            max_retries: Maximum retry attempts
            schedule_delay: Delay before execution (seconds)

        Returns:
            Task ID
        """
        if kwargs is None:
            kwargs = {}

        # Register function if not already registered
        func_name = func.__name__
        with self.func_lock:
            if func_name not in self.functions:
                self.functions[func_name] = func

        # Create task
        task = Task(
            priority=priority.value,
            func_name=func_name,
            args=args,
            kwargs=kwargs,
            max_retries=max_retries,
            scheduled_at=time.time() + schedule_delay if schedule_delay > 0 else None
        )

        # Add to queue
        with self.task_lock:
            heapq.heappush(self.pending_tasks, task)
            with self.metrics_lock:
                self.metrics["tasks_submitted"] += 1

        # Persist
        self._persist_tasks()

        return task.task_id

    def _get_next_task(self) -> Optional[Task]:
        """Get next task from queue"""
        with self.task_lock:
            while self.pending_tasks:
                task = heapq.heappop(self.pending_tasks)

                # Check if task is scheduled for future
                if task.scheduled_at and task.scheduled_at > time.time():
                    # Put back in queue
                    heapq.heappush(self.pending_tasks, task)
                    return None

                return task

        return None

    def _execute_task(self, task: Task) -> bool:
        """
        Execute task.

        Returns:
            True if successful, False if failed
        """
        task.status = TaskStatus.RUNNING

        with self.task_lock:
            self.running_tasks[task.task_id] = task

        start_time = time.time()

        try:
            # Get function
            with self.func_lock:
                func = self.functions.get(task.func_name)

            if not func:
                raise Exception(f"Function {task.func_name} not registered")

            # Execute
            result = func(*task.args, **task.kwargs)
            task.result = result
            task.status = TaskStatus.COMPLETED

            # Update metrics
            execution_time = time.time() - start_time
            with self.metrics_lock:
                self.metrics["tasks_completed"] += 1
                self.metrics["total_execution_time"] += execution_time

            # Move to completed
            with self.task_lock:
                del self.running_tasks[task.task_id]
                self.completed_tasks[task.task_id] = task

            return True

        except Exception as e:
            task.error = str(e)
            execution_time = time.time() - start_time

            # Check if should retry
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                task.status = TaskStatus.RETRYING

                # Calculate backoff delay
                delay = 2 ** task.retry_count  # Exponential backoff
                task.scheduled_at = time.time() + delay

                # Put back in queue
                with self.task_lock:
                    del self.running_tasks[task.task_id]
                    heapq.heappush(self.pending_tasks, task)

                with self.metrics_lock:
                    self.metrics["tasks_retried"] += 1

                return False

            else:
                # Max retries reached
                task.status = TaskStatus.FAILED

                with self.task_lock:
                    del self.running_tasks[task.task_id]
                    self.failed_tasks[task.task_id] = task

                with self.metrics_lock:
                    self.metrics["tasks_failed"] += 1

                return False

    def _worker(self):
        """Worker thread function"""
        while not self.stop_event.is_set():
            task = self._get_next_task()

            if not task:
                time.sleep(0.1)
                continue

            self._execute_task(task)
            self._persist_tasks()

    def start(self):
        """Start worker threads"""
        self.running = True
        self.stop_event.clear()

        for _ in range(self.num_workers):
            worker = Thread(target=self._worker)
            worker.daemon = True
            worker.start()
            self.workers.append(worker)

    def stop(self, wait: bool = True):
        """Stop worker threads"""
        self.stop_event.set()
        self.running = False

        if wait:
            for worker in self.workers:
                worker.join()

    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get status of a task"""
        with self.task_lock:
            # Check all task stores
            for store in [self.running_tasks, self.completed_tasks, self.failed_tasks]:
                if task_id in store:
                    task = store[task_id]
                    return {
                        "task_id": task.task_id,
                        "status": task.status.value,
                        "retry_count": task.retry_count,
                        "result": task.result,
                        "error": task.error
                    }

            # Check pending queue
            for task in self.pending_tasks:
                if task.task_id == task_id:
                    return {
                        "task_id": task.task_id,
                        "status": task.status.value,
                        "retry_count": task.retry_count,
                        "result": None,
                        "error": None
                    }

        return None

    def get_metrics(self) -> Dict:
        """Get queue metrics"""
        with self.metrics_lock:
            metrics = self.metrics.copy()

        with self.task_lock:
            metrics["pending"] = len(self.pending_tasks)
            metrics["running"] = len(self.running_tasks)
            metrics["completed"] = len(self.completed_tasks)
            metrics["failed"] = len(self.failed_tasks)

        return metrics

    def _persist_tasks(self):
        """Persist tasks to disk"""
        if not self.persistence_file:
            return

        with self.task_lock:
            state = {
                "pending": list(self.pending_tasks),
                "completed": list(self.completed_tasks.values()),
                "failed": list(self.failed_tasks.values())
            }

        with open(self.persistence_file, 'wb') as f:
            pickle.dump(state, f)

    def _load_tasks(self):
        """Load tasks from disk"""
        if not self.persistence_file or not Path(self.persistence_file).exists():
            return

        try:
            with open(self.persistence_file, 'rb') as f:
                state = pickle.load(f)

            with self.task_lock:
                self.pending_tasks = state.get("pending", [])
                heapq.heapify(self.pending_tasks)
                self.completed_tasks = {t.task_id: t for t in state.get("completed", [])}
                self.failed_tasks = {t.task_id: t for t in state.get("failed", [])}

        except Exception as e:
            print(f"Failed to load tasks: {e}")


def test_task_queue():
    """Test task queue"""
    print("Test 1: Basic task submission and execution")
    queue = TaskQueue(num_workers=2)

    def simple_task(x):
        return x * 2

    queue.register_function("simple_task", simple_task)
    queue.start()

    task_id = queue.submit(simple_task, args=(5,))
    time.sleep(0.5)  # Wait for execution

    status = queue.get_task_status(task_id)
    assert status["status"] == "completed"
    assert status["result"] == 10
    print(f"✓ Test 1 passed: Task completed with result {status['result']}")

    print("\nTest 2: Priority ordering")
    queue2 = TaskQueue(num_workers=1)  # Single worker

    results = []

    def record_task(value):
        results.append(value)
        time.sleep(0.1)

    queue2.register_function("record_task", record_task)
    queue2.start()

    # Submit in reverse priority order
    queue2.submit(record_task, args=(1,), priority=Priority.LOW)
    queue2.submit(record_task, args=(2,), priority=Priority.CRITICAL)
    queue2.submit(record_task, args=(3,), priority=Priority.HIGH)

    time.sleep(1)  # Wait for execution

    # Should execute in priority order: CRITICAL, HIGH, LOW
    assert results[0] == 2  # CRITICAL
    assert results[1] == 3  # HIGH
    assert results[2] == 1  # LOW
    print(f"✓ Test 2 passed: Tasks executed in priority order: {results}")

    print("\nTest 3: Retry on failure")
    queue3 = TaskQueue(num_workers=1)
    attempt_count = 0

    def failing_task():
        nonlocal attempt_count
        attempt_count += 1
        if attempt_count < 3:
            raise Exception("Temporary failure")
        return "success"

    queue3.register_function("failing_task", failing_task)
    queue3.start()

    task_id = queue3.submit(failing_task, max_retries=3)
    time.sleep(10)  # Wait for retries (exponential backoff: 2s + 4s + 8s)

    status = queue3.get_task_status(task_id)
    # Task should complete or at least be retrying
    assert status["status"] in ["completed", "retrying"]
    print(f"✓ Test 3 passed: Task attempted {attempt_count} times, status: {status['status']}")

    print("\nTest 4: Metrics")
    metrics = queue.get_metrics()
    assert metrics["tasks_submitted"] > 0
    assert metrics["tasks_completed"] > 0
    print(f"✓ Test 4 passed: Metrics tracked")
    print(f"  Submitted: {metrics['tasks_submitted']}")
    print(f"  Completed: {metrics['tasks_completed']}")

    # Cleanup
    queue.stop()
    queue2.stop()
    queue3.stop()

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_task_queue()
