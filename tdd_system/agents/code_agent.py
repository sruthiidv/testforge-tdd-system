"""Code Generation Agent: synthesizes clean implementation code passing generated test suites."""

import ast
import logging
from typing import Callable, Dict, List, Optional

from tdd_system.agents.base import BaseAgent
from tdd_system.config import SystemConfig
from tdd_system.llm.probabilistic import sample_candidate, sample_temperature
from tdd_system.llm.provider import LLMProvider
from tdd_system.models.schemas import CodeModule, ModuleSpec, PipelineEvent, TestModule

logger = logging.getLogger("tdd_system.code_agent")


class CodeAgent(BaseAgent):
    """Synthesizes minimal, robust source code to satisfy generated tests in a TDD workflow."""

    def __init__(
        self,
        config: Optional[SystemConfig] = None,
        provider: Optional[LLMProvider] = None,
        event_callback: Optional[Callable[[PipelineEvent], None]] = None,
    ):
        super().__init__(
            name="CodeAgent",
            config=config,
            provider=provider,
            event_callback=event_callback,
        )

    async def generate_code(
        self,
        module_spec: ModuleSpec,
        test_module: TestModule,
        batch_id: int,
        feedback: Optional[str] = None,
        failure_traceback: Optional[str] = None,
        version: int = 1,
        context_modules: Optional[Dict[str, str]] = None,
    ) -> CodeModule:
        """Synthesize source code satisfying the test suite using multi-candidate sampling."""
        self.emit_event(
            event_type="code_synthesis_started",
            batch_id=batch_id,
            module_name=module_spec.module_name,
            message=f"Synthesizing code for {module_spec.module_name} (v{version})...",
            payload={"version": version, "has_feedback": bool(feedback)},
        )

        system_prompt = (
            "You are a Principal Software Engineer following Test-Driven Development (TDD).\n"
            "Given a test suite and module specification, write clean, production-ready Python code that makes all tests pass.\n"
            "Rules:\n"
            "1. Implement all required classes, functions, and symbols.\n"
            "2. Ensure all types, methods, and return values match the tests exactly.\n"
            "3. Include proper type annotations, docstrings, and handle edge cases.\n"
            "4. If external libraries like fastapi, pydantic, requests, httpx are needed, import them cleanly.\n"
            "5. Return ONLY valid, executable Python source code without surrounding markdown text."
        )

        base_prompt = (
            f"Target File: {module_spec.file_path}\n"
            f"Module Name: {module_spec.module_name}\n"
            f"Description: {module_spec.description}\n"
            f"Exported Symbols: {', '.join(module_spec.exported_symbols)}\n"
            f"Dependencies: {', '.join(module_spec.dependencies)}\n\n"
            f"Pytest Test Suite ({test_module.test_file_path}) to satisfy:\n"
            f"```python\n{test_module.test_code}\n```\n"
        )

        if feedback or failure_traceback:
            base_prompt += (
                f"\n--- PREVIOUS ATTEMPT FAILED WITH FEEDBACK ---\n"
                f"Reviewer Feedback:\n{feedback or 'None'}\n"
                f"Test Traceback / Error:\n{failure_traceback or 'None'}\n"
                f"Please fix all identified bugs and satisfy the test cases.\n"
            )

        if context_modules:
            base_prompt += "\n--- EXISTING PROJECT MODULES CONTEXT ---\n"
            for m_name, m_code in context_modules.items():
                base_prompt += f"File: {m_name}\n```python\n{m_code[:400]}\n```\n"

        candidates: List[str] = []
        candidate_scores: List[float] = []

        # Multi-candidate probabilistic generation
        n_candidates = max(1, self.config.n_candidates)
        for i in range(n_candidates):
            temp = sample_temperature(
                base_temp=self.config.temperature * 0.8,
                min_temp=0.1,
                max_temp=0.6,
            )
            raw = await self.call_llm(
                prompt=base_prompt,
                system_prompt=system_prompt,
                temperature=temp,
            )
            code = self.extract_code_block(raw, "python")
            score = self._score_candidate_ast(code, module_spec)
            candidates.append(code)
            candidate_scores.append(score)

        # Probabilistic candidate selection
        best_code = sample_candidate(candidates, candidate_scores, temperature=0.5)
        imports, exports = self._extract_ast_info(best_code)

        code_module = CodeModule(
            module_name=module_spec.module_name,
            file_path=module_spec.file_path,
            code=best_code,
            imports=imports,
            exported_symbols=exports or module_spec.exported_symbols,
            batch_id=batch_id,
            version=version,
            generation_confidence=max(candidate_scores) if candidate_scores else 1.0,
        )

        self.emit_event(
            event_type="code_generated",
            batch_id=batch_id,
            module_name=module_spec.module_name,
            message=f"Code synthesized for {module_spec.module_name} (v{version}) with {len(exports)} exported symbols.",
            payload={
                "file_path": module_spec.file_path,
                "version": version,
                "confidence": code_module.generation_confidence,
            },
        )

        return code_module

    def _score_candidate_ast(self, code: str, module_spec: ModuleSpec) -> float:
        """Heuristic score based on Python AST parsing and symbol presence."""
        score = 0.5
        try:
            tree = ast.parse(code)
            score += 0.3  # Valid syntax

            defined_names = set()
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    defined_names.add(node.name)

            for sym in module_spec.exported_symbols:
                if sym in defined_names:
                    score += 0.2 / max(1, len(module_spec.exported_symbols))
        except SyntaxError:
            score = 0.1
        except Exception:
            score = 0.2
        return min(1.0, score)

    def _extract_ast_info(self, code: str) -> tuple[List[str], List[str]]:
        """Extract import statements and top-level definitions."""
        imports = []
        exports = []
        try:
            tree = ast.parse(code)
            for node in tree.body:
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        imports.append(f"{module}.{alias.name}")
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    exports.append(node.name)
        except Exception:
            pass
        return imports, exports
