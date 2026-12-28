"""Unit tests for individual agents: Orchestrator, TestAgent, CodeAgent, ReviewAgent."""

import pytest
from tdd_system.agents.code_agent import CodeAgent
from tdd_system.agents.orchestrator import OrchestratorAgent
from tdd_system.agents.review_agent import ReviewAgent
from tdd_system.agents.test_agent import TestAgent
from tdd_system.config import SystemConfig
from tdd_system.llm.provider import OfflineProbabilisticProvider
from tdd_system.models.schemas import ModuleSpec, RequirementSpec


@pytest.mark.asyncio
async def test_orchestrator_agent():
    config = SystemConfig(provider="offline")
    provider = OfflineProbabilisticProvider(config)
    orchestrator = OrchestratorAgent(config=config, provider=provider)

    req = RequirementSpec(description="Build an async task queue with scheduler and worker pool")
    plan = await orchestrator.create_plan(req)

    assert plan is not None
    assert len(plan.batches) >= 2
    assert plan.total_modules >= 2
    assert any("task_queue" in b.modules[0].module_name for b in plan.batches)


@pytest.mark.asyncio
async def test_test_agent_generation():
    config = SystemConfig(provider="offline")
    provider = OfflineProbabilisticProvider(config)
    test_agent = TestAgent(config=config, provider=provider)

    mod_spec = ModuleSpec(
        module_name="task_queue.models",
        file_path="task_queue/models.py",
        test_path="tests/test_models.py",
        description="Task models and retry policy",
        exported_symbols=["TaskStatus", "RetryPolicy", "Task"],
    )

    test_mod = await test_agent.generate_tests(mod_spec, batch_id=1)
    assert test_mod.module_name == "task_queue.models"
    assert "def test_" in test_mod.test_code
    assert len(test_mod.test_cases) > 0


@pytest.mark.asyncio
async def test_code_agent_generation():
    config = SystemConfig(provider="offline")
    provider = OfflineProbabilisticProvider(config)
    code_agent = CodeAgent(config=config, provider=provider)
    test_agent = TestAgent(config=config, provider=provider)

    mod_spec = ModuleSpec(
        module_name="task_queue.models",
        file_path="task_queue/models.py",
        test_path="tests/test_models.py",
        description="Task models and retry policy",
        exported_symbols=["TaskStatus", "RetryPolicy", "Task"],
    )

    test_mod = await test_agent.generate_tests(mod_spec, batch_id=1)
    code_mod = await code_agent.generate_code(mod_spec, test_mod, batch_id=1)

    assert code_mod.module_name == "task_queue.models"
    assert "class TaskStatus" in code_mod.code or "Task" in code_mod.code


@pytest.mark.asyncio
async def test_review_agent_verification():
    config = SystemConfig(provider="offline")
    provider = OfflineProbabilisticProvider(config)
    test_agent = TestAgent(config=config, provider=provider)
    code_agent = CodeAgent(config=config, provider=provider)
    review_agent = ReviewAgent(config=config, provider=provider)

    mod_spec = ModuleSpec(
        module_name="task_queue.models",
        file_path="task_queue/models.py",
        test_path="tests/test_models.py",
        description="Task models and retry policy",
        exported_symbols=["TaskStatus", "RetryPolicy", "Task"],
    )

    test_mod = await test_agent.generate_tests(mod_spec, batch_id=1)
    code_mod = await code_agent.generate_code(mod_spec, test_mod, batch_id=1)
    report = await review_agent.review_module(mod_spec, test_mod, code_mod, batch_id=1)

    assert report is not None
    assert report.approved is True
    assert report.score.overall_score >= 0.80
