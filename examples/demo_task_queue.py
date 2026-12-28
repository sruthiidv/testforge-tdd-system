"""End-to-End TDD Demo: Building an Async Task Queue with Priority Scheduling."""

import asyncio
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tdd_system.config import SystemConfig
from tdd_system.cli import terminal_event_logger
from tdd_system.pipeline.runner import AsyncPipelineRunner


async def run_demo():
    print("Starting Task Queue TDD multi-agent generation...")
    config = SystemConfig(
        provider="offline",
        output_dir="./examples/output_task_queue",
        temperature=0.6,
        n_candidates=2,
    )
    runner = AsyncPipelineRunner(config=config, event_callback=terminal_event_logger)
    plan, report, repo_summary = await runner.run(
        "Build an asynchronous task queue system with priority scheduling and retry policies"
    )
    print(f"\nTask Queue Demo completed! Output written to: {repo_summary['output_directory']}")
    print(f"Summary: {report.approved_modules}/{report.total_modules} modules verified & approved.")


if __name__ == "__main__":
    asyncio.run(run_demo())
