"""End-to-End integration test for the Async Pipeline Runner."""

import tempfile
import pytest
from tdd_system.config import SystemConfig
from tdd_system.pipeline.runner import AsyncPipelineRunner


@pytest.mark.asyncio
async def test_async_pipeline_runner_end_to_end():
    with tempfile.TemporaryDirectory() as tmpdir:
        config = SystemConfig(
            provider="offline",
            output_dir=tmpdir,
            temperature=0.5,
            n_candidates=1,
            batch_size=2,
            max_retries=2,
        )

        runner = AsyncPipelineRunner(config=config)
        plan, report, repo_summary = await runner.run(
            "Build an asynchronous task queue system with priority scheduling and retry policies"
        )

        assert plan is not None
        assert report is not None
        assert report.success is True
        assert report.approved_modules == plan.total_modules
        assert len(repo_summary["written_files"]) > 0
        assert "README.md" in repo_summary["written_files"]


@pytest.mark.asyncio
async def test_async_pipeline_rate_limiter():
    with tempfile.TemporaryDirectory() as tmpdir:
        config = SystemConfig(
            provider="offline",
            output_dir=tmpdir,
            temperature=0.5,
            n_candidates=1,
            batch_size=2,
            max_retries=2,
        )

        runner = AsyncPipelineRunner(config=config)
        plan, report, repo_summary = await runner.run(
            "Build a token bucket and sliding window rate limiter system"
        )

        assert report.success is True
        assert report.approved_modules == 2
