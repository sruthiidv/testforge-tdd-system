"""Base Agent architecture for probabilistic agents."""

import abc
import logging
import re
import time
from typing import Any, Callable, Dict, Optional

from tdd_system.config import SystemConfig
from tdd_system.llm.provider import LLMProvider, get_provider
from tdd_system.models.schemas import PipelineEvent

logger = logging.getLogger("tdd_system.agents")


class BaseAgent(abc.ABC):
    """Abstract Base Agent supporting async execution, telemetry events, and LLM calls."""

    def __init__(
        self,
        name: str,
        config: Optional[SystemConfig] = None,
        provider: Optional[LLMProvider] = None,
        event_callback: Optional[Callable[[PipelineEvent], None]] = None,
    ):
        self.name = name
        self.config = config or SystemConfig()
        self.provider = provider or get_provider(self.config)
        self.event_callback = event_callback

    def emit_event(
        self,
        event_type: str,
        batch_id: int,
        module_name: str,
        message: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Emit telemetry event to pipeline listeners."""
        event = PipelineEvent(
            event_type=event_type,
            agent_name=self.name,
            batch_id=batch_id,
            module_name=module_name,
            message=message,
            timestamp=time.time(),
            payload=payload or {},
        )
        if self.event_callback:
            try:
                self.event_callback(event)
            except Exception as e:
                logger.error(f"Error in event callback: {e}")

    async def call_llm(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        json_mode: bool = False,
    ) -> str:
        """Invoke underlying LLM provider with temperature and nucleus sampling."""
        eff_temp = temperature if temperature is not None else self.config.temperature
        eff_top_p = top_p if top_p is not None else self.config.top_p
        return await self.provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=eff_temp,
            top_p=eff_top_p,
            json_mode=json_mode,
        )

    def extract_code_block(self, text: str, lang: str = "python") -> str:
        """Extract code from markdown code fences or return stripped string."""
        pattern = rf"```{lang}\s*(.*?)\s*```"
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()

        # Try generic code block ``` ... ```
        generic_match = re.search(r"```\s*(.*?)\s*```", text, re.DOTALL)
        if generic_match:
            return generic_match.group(1).strip()

        return text.strip()
