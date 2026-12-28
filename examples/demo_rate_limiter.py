"""End-to-End TDD Demo: Building a Token Bucket Rate Limiter."""

import asyncio
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tdd_system.config import SystemConfig
from tdd_system.cli import terminal_event_logger
from tdd_system.pipeline.runner import AsyncPipelineRunner


async def run_demo():
    print("Starting Rate Limiter TDD multi-agent generation...")
    config = SystemConfig(
        provider="offline",
        output_dir="./examples/output_rate_limiter",
        temperature=0.6,
        n_candidates=2,
    )
    runner = AsyncPipelineRunner(config=config, event_callback=terminal_event_logger)
    plan, report, repo_summary = await runner.run(
        "Build a token bucket and sliding window rate limiter system for API clients"
    )
    print(f"\nRate Limiter Demo completed! Output written to: {repo_summary['output_directory']}")
    print(f"Summary: {report.approved_modules}/{report.total_modules} modules verified & approved.")


if __name__ == "__main__":
    asyncio.run(run_demo())
