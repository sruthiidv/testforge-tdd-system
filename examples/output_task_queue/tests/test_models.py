"""Unit tests for task_queue.models."""
import pytest
from task_queue.models import TaskStatus, RetryPolicy, Task

def test_task_status_enum():
    assert TaskStatus.PENDING.value == "PENDING"
    assert TaskStatus.RUNNING.value == "RUNNING"
    assert TaskStatus.COMPLETED.value == "COMPLETED"
    assert TaskStatus.FAILED.value == "FAILED"

def test_retry_policy():
    policy = RetryPolicy(max_retries=3, backoff_factor=1.5)
    assert policy.max_retries == 3
    assert policy.backoff_factor == 1.5
    assert policy.can_retry(1) is True
    assert policy.can_retry(3) is False

def test_task_creation_and_execution():
    def dummy_action(x, y):
        return x + y
    
    task = Task(task_id="t1", name="add_task", priority=10, action=dummy_action, args=(2, 3))
    assert task.status == TaskStatus.PENDING
    assert task.priority == 10
    result = task.execute()
    assert result == 5
    assert task.status == TaskStatus.COMPLETED

def test_task_failure_handling():
    def failing_action():
        raise ValueError("Simulated error")
    
    task = Task(task_id="t2", name="fail_task", priority=5, action=failing_action)
    with pytest.raises(ValueError):
        task.execute()
    assert task.status == TaskStatus.FAILED