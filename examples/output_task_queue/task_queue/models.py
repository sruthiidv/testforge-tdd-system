"""Domain models for task queue."""
from enum import Enum
from dataclasses import dataclass, field
from typing import Callable, Any, Tuple, Dict, Optional

class TaskStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

@dataclass
class RetryPolicy:
    max_retries: int = 3
    backoff_factor: float = 1.0

    def can_retry(self, current_attempts: int) -> bool:
        return current_attempts < self.max_retries

@dataclass
class Task:
    task_id: str
    name: str
    priority: int = 0
    action: Optional[Callable[..., Any]] = None
    args: Tuple[Any, ...] = field(default_factory=tuple)
    kwargs: Dict[str, Any] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    retries_left: int = 3
    result: Any = None
    error: Optional[Exception] = None

    def execute(self) -> Any:
        self.status = TaskStatus.RUNNING
        if self.action is None:
            self.status = TaskStatus.COMPLETED
            return None
        try:
            self.result = self.action(*self.args, **self.kwargs)
            self.status = TaskStatus.COMPLETED
            return self.result
        except Exception as e:
            self.error = e
            self.status = TaskStatus.FAILED
            raise