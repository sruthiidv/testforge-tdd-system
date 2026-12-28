"""Unit tests for task_queue.worker."""
import pytest
from task_queue.models import Task, TaskStatus, RetryPolicy
from task_queue.scheduler import TaskScheduler
from task_queue.worker import TaskWorker

def test_worker_run_successful_task():
    worker = TaskWorker(worker_id="w1")
    task = Task(task_id="w_t1", name="job", priority=1, action=lambda: "success")
    res = worker.run_task(task)
    assert res == "success"
    assert task.status == TaskStatus.COMPLETED
    assert worker.stats["completed"] == 1

def test_worker_process_batch():
    scheduler = TaskScheduler()
    for i in range(3):
        scheduler.submit(Task(task_id=f"b_{i}", name=f"batch_{i}", priority=i, action=lambda x=i: x*2))
    
    worker = TaskWorker(worker_id="w2")
    results = worker.process_batch(scheduler, max_tasks=5)
    assert len(results) == 3
    assert scheduler.size() == 0