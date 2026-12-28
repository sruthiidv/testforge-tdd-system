"""Asynchronous pipeline runner executing parallel batch streaming across the 3 TDD agents."""

import asyncio
import logging
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

from tdd_system.agents.code_agent import CodeAgent
from tdd_system.agents.orchestrator import OrchestratorAgent
from tdd_system.agents.review_agent import ReviewAgent
from tdd_system.agents.test_agent import TestAgent
from tdd_system.config import SystemConfig
from tdd_system.llm.provider import LLMProvider, get_provider
from tdd_system.models.schemas import (
    ModuleBatch,
    PipelineEvent,
    PipelineReport,
    ProjectPlan,
    RequirementSpec,
)
from tdd_system.pipeline.queue_manager import AsyncPipelineQueues, BatchQueueItem
from tdd_system.storage.repo_builder import RepoBuilder

logger = logging.getLogger("tdd_system.pipeline")


class AsyncPipelineRunner:
    """Coordinates parallel batch execution across Orchestrator, Test, Code, and Review agents."""

    def __init__(
        self,
        config: Optional[SystemConfig] = None,
        provider: Optional[LLMProvider] = None,
        event_callback: Optional[Callable[[PipelineEvent], None]] = None,
    ):
        self.config = config or SystemConfig()
        self.provider = provider or get_provider(self.config)
        self.event_callback = event_callback

        # Initialize agents
        self.orchestrator = OrchestratorAgent(self.config, self.provider, self.event_callback)
        self.test_agent = TestAgent(self.config, self.provider, self.event_callback)
        self.code_agent = CodeAgent(self.config, self.provider, self.event_callback)
        self.review_agent = ReviewAgent(self.config, self.provider, self.event_callback)
        self.repo_builder = RepoBuilder(self.config.output_dir)

    async def run(
        self,
        requirement_text: str,
        constraints: Optional[List[str]] = None,
    ) -> Tuple[ProjectPlan, PipelineReport, Dict[str, Any]]:
        """Execute full asynchronous TDD pipeline from requirement to verified repository."""
        start_time = time.time()
        queues = AsyncPipelineQueues(maxsize=self.config.max_queue_size)

        # 1. Orchestrator creates project plan and batches
        req_spec = RequirementSpec(
            description=requirement_text,
            constraints=constraints or [],
        )
        plan = await self.orchestrator.create_plan(req_spec)

        # Context files accumulation (for inter-module imports)
        context_files: Dict[str, str] = {}
        approved_items: List[BatchQueueItem] = []
        total_retries = 0

        # Worker tasks
        async def test_worker():
            while True:
                item: BatchQueueItem = await queues.test_queue.get()
                try:
                    if item.is_sentinel:
                        await queues.code_queue.put(item)
                        break

                    # Generate tests
                    test_mod = await self.test_agent.generate_tests(
                        module_spec=item.module_spec,
                        batch_id=item.batch_id,
                        context_modules=context_files,
                    )
                    item.test_module = test_mod
                    await queues.code_queue.put(item)
                finally:
                    queues.test_queue.task_done()

        async def code_worker():
            while True:
                item: BatchQueueItem = await queues.code_queue.get()
                try:
                    if item.is_sentinel:
                        await queues.review_queue.put(item)
                        break

                    # Generate code
                    code_mod = await self.code_agent.generate_code(
                        module_spec=item.module_spec,
                        test_module=item.test_module,  # type: ignore
                        batch_id=item.batch_id,
                        feedback=item.feedback,
                        failure_traceback=item.failure_traceback,
                        version=item.retry_count + 1,
                        context_modules=context_files,
                    )
                    item.code_module = code_mod
                    await queues.review_queue.put(item)
                finally:
                    queues.code_queue.task_done()

        async def review_worker():
            nonlocal total_retries
            while True:
                item: BatchQueueItem = await queues.review_queue.get()
                try:
                    if item.is_sentinel:
                        await queues.output_queue.put(item)
                        break

                    # Review code in isolated sandbox
                    report = await self.review_agent.review_module(
                        module_spec=item.module_spec,
                        test_module=item.test_module,  # type: ignore
                        code_module=item.code_module,  # type: ignore
                        batch_id=item.batch_id,
                        retry_count=item.retry_count,
                        context_files=context_files,
                    )
                    item.review_report = report

                    if report.approved or item.retry_count >= self.config.max_retries:
                        # Success or max retries reached: advance to output
                        if item.code_module:
                            context_files[item.code_module.file_path] = item.code_module.code
                        if item.test_module:
                            context_files[item.test_module.test_file_path] = item.test_module.test_code
                        await queues.output_queue.put(item)
                    else:
                        # Feedback loop: send back to code agent
                        total_retries += 1
                        item.retry_count += 1
                        item.feedback = report.feedback
                        if report.execution_result:
                            item.failure_traceback = report.execution_result.failure_traceback
                        await queues.code_queue.put(item)
                finally:
                    queues.review_queue.task_done()

        # Start background workers concurrently
        test_task = asyncio.create_task(test_worker())
        code_task = asyncio.create_task(code_worker())
        review_task = asyncio.create_task(review_worker())

        # Feed batches into the pipeline
        for batch in plan.batches:
            for mod in batch.modules:
                item = BatchQueueItem(batch_id=batch.batch_id, module_spec=mod)
                await queues.test_queue.put(item)

        # Send sentinel token into the entry queue
        await queues.test_queue.put(AsyncPipelineQueues.create_sentinel())

        # Collect output
        while True:
            item = await queues.output_queue.get()
            queues.output_queue.task_done()
            if item.is_sentinel:
                break
            approved_items.append(item)

        # Wait for all workers to cleanly terminate
        await asyncio.gather(test_task, code_task, review_task)

        # Materialize files in repository
        repo_summary = self.repo_builder.build_repository(plan, approved_items)

        duration = time.time() - start_time
        approved_count = sum(1 for it in approved_items if it.review_report and it.review_report.approved)

        modules_summary = []
        for it in approved_items:
            modules_summary.append({
                "module_name": it.module_spec.module_name,
                "file_path": it.module_spec.file_path,
                "test_path": it.module_spec.test_path,
                "approved": it.review_report.approved if it.review_report else True,
                "score": it.review_report.score.overall_score if it.review_report else 1.0,
                "retries": it.retry_count,
            })

        pipeline_report = PipelineReport(
            requirement=requirement_text,
            total_batches=len(plan.batches),
            total_modules=plan.total_modules,
            approved_modules=approved_count,
            total_retries=total_retries,
            duration_seconds=duration,
            modules=modules_summary,
            success=(approved_count == plan.total_modules),
        )

        self.orchestrator.emit_event(
            event_type="pipeline_completed",
            batch_id=0,
            module_name="root",
            message=f"Pipeline finished in {duration:.2f}s! ({approved_count}/{plan.total_modules} approved).",
            payload=pipeline_report.to_dict(),
        )

        return plan, pipeline_report, repo_summary
