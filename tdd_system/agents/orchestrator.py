"""Orchestrator Agent: requirement analysis, architecture blueprinting, and batch scheduling."""

import json
import logging
from typing import Any, Callable, Dict, List, Optional

from tdd_system.agents.base import BaseAgent
from tdd_system.config import SystemConfig
from tdd_system.llm.provider import LLMProvider
from tdd_system.models.schemas import (
    ModuleBatch,
    ModuleSpec,
    PipelineEvent,
    ProjectPlan,
    RequirementSpec,
)

logger = logging.getLogger("tdd_system.orchestrator")


class OrchestratorAgent(BaseAgent):
    """Deconstructs user requirements into an architectural blueprint, file tree, and execution batches."""

    def __init__(
        self,
        config: Optional[SystemConfig] = None,
        provider: Optional[LLMProvider] = None,
        event_callback: Optional[Callable[[PipelineEvent], None]] = None,
    ):
        super().__init__(
            name="Orchestrator",
            config=config,
            provider=provider,
            event_callback=event_callback,
        )

    async def create_plan(self, requirement: RequirementSpec) -> ProjectPlan:
        """Analyze requirement and synthesize structured project plan and batches."""
        self.emit_event(
            event_type="planning_started",
            batch_id=0,
            module_name="root",
            message=f"Analyzing requirement: {requirement.description[:80]}...",
        )

        system_prompt = (
            "You are an expert Lead Software Architect practicing Test-Driven Development (TDD).\n"
            "Given a requirement, decompose it into a clean, modular repository architecture.\n"
            "Output must be a valid JSON object matching the following structure:\n"
            "{\n"
            '  "summary": "High level description of architecture",\n'
            '  "directory_structure": ["dir/file1.py", "tests/test_file1.py"],\n'
            '  "batches": [\n'
            "    {\n"
            '      "batch_id": 1,\n'
            '      "modules": [\n'
            "        {\n"
            '          "module_name": "package.module",\n'
            '          "file_path": "package/module.py",\n'
            '          "test_path": "tests/test_module.py",\n'
            '          "description": "...",\n'
            '          "exported_symbols": ["ClassA", "function_b"],\n'
            '          "dependencies": [],\n'
            '          "interface_contract": "Details of methods, args, and returns"\n'
            "        }\n"
            "      ]\n"
            "    }\n"
            "  ]\n"
            "}\n"
            "Ensure batch 1 has foundational modules with zero external dependencies, followed by dependent modules in subsequent batches."
        )

        user_prompt = f"Requirement:\n{requirement.description}\nTarget Language: {requirement.target_language}\nConstraints: {requirement.constraints}"

        raw_response = await self.call_llm(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=self.config.temperature,
            json_mode=True,
        )

        plan_data = self._parse_plan_json(raw_response, requirement)

        batches: List[ModuleBatch] = []
        total_modules = 0

        for b_dict in plan_data.get("batches", []):
            b_id = b_dict.get("batch_id", len(batches) + 1)
            modules = []
            for m in b_dict.get("modules", []):
                mod_spec = ModuleSpec(
                    module_name=m["module_name"],
                    file_path=m["file_path"],
                    test_path=m["test_path"],
                    description=m.get("description", ""),
                    exported_symbols=m.get("exported_symbols", []),
                    dependencies=m.get("dependencies", []),
                    interface_contract=m.get("interface_contract", ""),
                )
                modules.append(mod_spec)
                total_modules += 1
            batches.append(ModuleBatch(batch_id=b_id, modules=modules))

        plan = ProjectPlan(
            requirement=requirement,
            architecture_summary=plan_data.get("summary", "Modular TDD Architecture"),
            directory_structure=plan_data.get("directory_structure", []),
            batches=batches,
            total_modules=total_modules,
        )

        self.emit_event(
            event_type="plan_created",
            batch_id=0,
            module_name="root",
            message=f"Plan generated with {len(batches)} batches and {total_modules} total modules.",
            payload={"batches_count": len(batches), "total_modules": total_modules},
        )

        return plan

    def _parse_plan_json(self, raw_text: str, requirement: RequirementSpec) -> Dict[str, Any]:
        """Safely parse or extract JSON from LLM output."""
        try:
            # First try direct json load
            return json.loads(raw_text)
        except Exception:
            pass

        # Try extracting ```json ... ``` code fence
        cleaned = self.extract_code_block(raw_text, "json")
        try:
            return json.loads(cleaned)
        except Exception as e:
            logger.warning(f"Could not parse LLM JSON plan: {e}. Generating fallback plan.")
            from tdd_system.llm.probabilistic import ProbabilisticEngine
            return ProbabilisticEngine(self.config.random_seed).synthesize_architecture_plan(requirement.description)
