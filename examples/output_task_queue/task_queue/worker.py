"""Task worker execution pool."""
from typing import Dict, Any, List
from task_queue.models import Task, TaskStatus
from task_queue.scheduler import TaskScheduler

class TaskWorker:
    """Executes tasks from scheduler."""

    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.stats: Dict[str, int] = {"completed": 0, "failed": 0}

    def run_task(self, task: Task) -> Any:
        try:
            res = task.execute()
            self.stats["completed"] += 1
            return res
        except Exception:
            self.stats["failed"] += 1
            raise

    def process_batch(self, scheduler: TaskScheduler, max_tasks: int = 10) -> List[Any]:
        results = []
        count = 0
        while count < max_tasks:
            task = scheduler.get_next()
            if not task:
                break
            try:
                res = self.run_task(task)
                results.append(res)
            except Exception as e:
                results.append(e)
            count += 1
        return results