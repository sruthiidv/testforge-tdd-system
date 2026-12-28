"""Test Generation Agent: synthesizes rigorous TDD test suites before implementation."""

import logging
import re
from typing import Callable, Dict, List, Optional

from tdd_system.agents.base import BaseAgent
from tdd_system.config import SystemConfig
from tdd_system.llm.probabilistic import sample_temperature
from tdd_system.llm.provider import LLMProvider
from tdd_system.models.schemas import (
    ModuleSpec,
    PipelineEvent,
    TestCaseSpec,
    TestModule,
)

logger = logging.getLogger("tdd_system.test_agent")


class TestAgent(BaseAgent):
    """Generates executable pytest suites following strict TDD contracts."""

    __test__ = False

    def __init__(
        self,
        config: Optional[SystemConfig] = None,
        provider: Optional[LLMProvider] = None,
        event_callback: Optional[Callable[[PipelineEvent], None]] = None,
    ):
        super().__init__(
            name="TestAgent",
            config=config,
            provider=provider,
            event_callback=event_callback,
        )

    async def generate_tests(
        self,
        module_spec: ModuleSpec,
        batch_id: int,
        context_modules: Optional[Dict[str, str]] = None,
    ) -> TestModule:
        """Stochastically generate a comprehensive pytest test suite for a module spec."""
        sampled_temp = sample_temperature(
            base_temp=self.config.temperature,
            min_temp=0.4,
            max_temp=0.85,
        )

        self.emit_event(
            event_type="test_generation_started",
            batch_id=batch_id,
            module_name=module_spec.module_name,
            message=f"Generating tests for {module_spec.module_name} (T={sampled_temp:.2f})...",
            payload={"temperature": sampled_temp},
        )

        system_prompt = (
            "You are a Senior Quality & TDD Test Engineer.\n"
            "Write an exhaustive, production-grade Pytest test suite for the given module specification.\n"
            "Rules:\n"
            "1. Tests must directly import the specified module and exported symbols.\n"
            "2. Include unit tests for all public methods and behaviors.\n"
            "3. Include tests for boundary conditions, edge cases, and invalid inputs raising expected exceptions.\n"
            "4. IMPORTANT: If testing functions that make external HTTP/API network calls or require external services, ALWAYS mock or monkeypatch them (using unittest.mock.patch, MagicMock, or pytest fixtures) so tests execute 100% reliably in an isolated sandbox without internet access.\n"
            "5. Return ONLY valid, executable Python test code. No explanatory markdown outside code fences."
        )

        prompt = (
            f"Generate pytest test file: {module_spec.test_path}\n"
            f"Target Module: {module_spec.module_name} ({module_spec.file_path})\n"
            f"Description: {module_spec.description}\n"
            f"Exported Symbols: {', '.join(module_spec.exported_symbols)}\n"
            f"Dependencies: {', '.join(module_spec.dependencies)}\n"
            f"Interface Contract:\n{module_spec.interface_contract}\n"
        )

        if context_modules:
            prompt += "\nContext of already defined dependent modules:\n"
            for m_name, m_code in context_modules.items():
                prompt += f"--- {m_name} ---\n{m_code[:400]}\n"

        raw_response = await self.call_llm(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=sampled_temp,
        )

        test_code = self.extract_code_block(raw_response, "python")
        test_cases = self._extract_test_cases(test_code)

        test_module = TestModule(
            module_name=module_spec.module_name,
            test_file_path=module_spec.test_path,
            target_file_path=module_spec.file_path,
            test_code=test_code,
            test_cases=test_cases,
            batch_id=batch_id,
            generation_temperature=sampled_temp,
        )

        self.emit_event(
            event_type="test_generated",
            batch_id=batch_id,
            module_name=module_spec.module_name,
            message=f"Generated {len(test_cases)} test cases for {module_spec.module_name}.",
            payload={
                "test_file": module_spec.test_path,
                "test_case_count": len(test_cases),
            },
        )

        return test_module

    def _extract_test_cases(self, test_code: str) -> List[TestCaseSpec]:
        """Extract test function names from python source code."""
        test_cases = []
        matches = re.findall(r"def (test_[a-zA-Z0-9_]+)\s*\(", test_code)
        for name in matches:
            is_edge = any(w in name for w in ["edge", "fail", "error", "invalid", "overflow", "empty"])
            test_cases.append(
                TestCaseSpec(
                    test_name=name,
                    description=name.replace("test_", "").replace("_", " "),
                    is_edge_case=is_edge,
                )
            )
        return test_cases
