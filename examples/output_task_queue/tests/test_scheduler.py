"""Unit tests for task_queue.scheduler."""
import pytest
from task_queue.models import Task, TaskStatus
from task_queue.scheduler import TaskScheduler

def test_scheduler_priority_order():
    scheduler = TaskScheduler()
    t_low = Task(task_id="t1", name="low", priority=1)
    t_high = Task(task_id="t2", name="high", priority=100)
    t_mid = Task(task_id="t3", name="mid", priority=50)

    scheduler.submit(t_low)
    scheduler.submit(t_high)
    scheduler.submit(t_mid)

    assert scheduler.size() == 3
    first = scheduler.get_next()
    assert first is not None
    assert first.task_id == "t2"
    second = scheduler.get_next()
    assert second is not None
    assert second.task_id == "t3"
    third = scheduler.get_next()
    assert third is not None
    assert third.task_id == "t1"
    assert scheduler.get_next() is None

def test_scheduler_cancel():
    scheduler = TaskScheduler()
    t1 = Task(task_id="c1", name="cancel_me", priority=10)
    scheduler.submit(t1)
    assert scheduler.cancel("c1") is True
    assert scheduler.size() == 0
    assert scheduler.cancel("non_existent") is False