"""Task scheduler implementation using priority queue."""
import heapq
from typing import Optional, List, Dict
from task_queue.models import Task, TaskStatus

class TaskScheduler:
    """Manages prioritized queue of tasks."""

    def __init__(self):
        self._heap: List[tuple] = []
        self._tasks: Dict[str, Task] = {}
        self._counter: int = 0

    def submit(self, task: Task) -> None:
        self._counter += 1
        # Invert priority so higher integer = popped first
        heapq.heappush(self._heap, (-task.priority, self._counter, task.task_id))
        self._tasks[task.task_id] = task

    def get_next(self) -> Optional[Task]:
        while self._heap:
            _, _, task_id = heapq.heappop(self._heap)
            if task_id in self._tasks:
                return self._tasks.pop(task_id)
        return None

    def cancel(self, task_id: str) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def size(self) -> int:
        return len(self._tasks)