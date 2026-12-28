"""Asynchronous bounded queue management for streaming parallel batches across agents."""

import asyncio
from dataclasses import dataclass, field
from typing import Dict, Optional

from tdd_system.models.schemas import (
    CodeModule,
    ModuleSpec,
    ReviewReport,
    TestModule,
)


@dataclass
class BatchQueueItem:
    """Artifact bundle moving through the streaming agent pipeline."""
    batch_id: int
    module_spec: ModuleSpec
    test_module: Optional[TestModule] = None
    code_module: Optional[CodeModule] = None
    review_report: Optional[ReviewReport] = None
    retry_count: int = 0
    feedback: Optional[str] = None
    failure_traceback: Optional[str] = None
    is_sentinel: bool = False


class AsyncPipelineQueues:
    """Manages the interconnected async queues bridging Orchestrator, TestAgent, CodeAgent, and ReviewAgent."""

    def __init__(self, maxsize: int = 10):
        # 1. Orchestrator -> TestAgent
        self.test_queue: asyncio.Queue[BatchQueueItem] = asyncio.Queue(maxsize=maxsize)
        # 2. TestAgent -> CodeAgent (and ReviewAgent feedback retries -> CodeAgent)
        self.code_queue: asyncio.Queue[BatchQueueItem] = asyncio.Queue(maxsize=maxsize)
        # 3. CodeAgent -> ReviewAgent
        self.review_queue: asyncio.Queue[BatchQueueItem] = asyncio.Queue(maxsize=maxsize)
        # 4. ReviewAgent -> Output Collector / RepoBuilder
        self.output_queue: asyncio.Queue[BatchQueueItem] = asyncio.Queue(maxsize=maxsize)

    @classmethod
    def create_sentinel(cls) -> BatchQueueItem:
        """Create a termination sentinel token to signal stage completion."""
        dummy_spec = ModuleSpec(
            module_name="__SENTINEL__",
            file_path="",
            test_path="",
            description="",
        )
        return BatchQueueItem(batch_id=-1, module_spec=dummy_spec, is_sentinel=True)
