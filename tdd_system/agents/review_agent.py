"""Review and Validation Agent: executes tests in sandbox, computes Bayesian scores, and drives feedback."""

import ast
import json
import logging
from typing import Callable, Dict, Optional

from tdd_system.agents.base import BaseAgent
from tdd_system.config import SystemConfig
from tdd_system.executor.test_runner import SandboxTestRunner
from tdd_system.llm.probabilistic import (
    bayesian_expected_pass_rate,
    compute_probabilistic_quality_score,
)
from tdd_system.llm.provider import LLMProvider
from tdd_system.models.schemas import (
    CodeModule,
    ExecutionResult,
    ModuleSpec,
    PipelineEvent,
    ReviewReport,
    ReviewScore,
    TestModule,
)

logger = logging.getLogger("tdd_system.review_agent")


class ReviewAgent(BaseAgent):
    """Validates code in sandbox execution, assesses static quality, and computes probabilistic score."""

    def __init__(
        self,
        config: Optional[SystemConfig] = None,
        provider: Optional[LLMProvider] = None,
        event_callback: Optional[Callable[[PipelineEvent], None]] = None,
        runner: Optional[SandboxTestRunner] = None,
    ):
        super().__init__(
            name="ReviewAgent",
            config=config,
            provider=provider,
            event_callback=event_callback,
        )
        self.runner = runner or SandboxTestRunner(
            timeout_seconds=self.config.execution_timeout_seconds
        )

    async def review_module(
        self,
        module_spec: ModuleSpec,
        test_module: TestModule,
        code_module: CodeModule,
        batch_id: int,
        retry_count: int = 0,
        context_files: Optional[Dict[str, str]] = None,
    ) -> ReviewReport:
        """Run sandbox test execution and evaluate holistic quality metrics."""
        self.emit_event(
            event_type="review_started",
            batch_id=batch_id,
            module_name=module_spec.module_name,
            message=f"Executing sandbox tests for {module_spec.module_name}...",
            payload={"retry_count": retry_count},
        )

        # 1. Execute sandbox tests
        exec_result: ExecutionResult = self.runner.run_tests(
            test_module=test_module,
            code_module=code_module,
            context_files=context_files,
        )

        # 2. Compute Bayesian expected pass rate
        bayesian_pass = bayesian_expected_pass_rate(
            k_passed=exec_result.passed_tests,
            n_total=exec_result.total_tests,
        )
        raw_pass_rate = 1.0 if exec_result.passed else exec_result.pass_rate

        # 3. Static quality analysis
        static_score, static_feedback = self._analyze_static_quality(code_module.code)

        # 4. Coverage and confidence heuristics
        coverage_est = min(1.0, len(test_module.test_cases) / max(1, len(module_spec.exported_symbols) * 2))
        confidence = code_module.generation_confidence

        # 5. Composite score
        overall = compute_probabilistic_quality_score(
            pass_rate=raw_pass_rate,
            static_quality=static_score,
            coverage_estimate=coverage_est,
            confidence_score=confidence,
        )

        score = ReviewScore(
            pass_rate=raw_pass_rate,
            static_quality=static_score,
            coverage_estimate=coverage_est,
            confidence_score=confidence,
            overall_score=overall,
        )

        # Decision rule
        approved = exec_result.passed and (overall >= self.config.review_pass_threshold)

        feedback_notes = []
        if not exec_result.passed:
            feedback_notes.append(f"Test Execution Failed ({exec_result.passed_tests}/{exec_result.total_tests} passed).")
            if exec_result.failure_traceback:
                feedback_notes.append(f"Traceback:\n{exec_result.failure_traceback[:500]}")
        else:
            feedback_notes.append("All unit tests passed successfully in isolated sandbox.")

        if static_feedback:
            feedback_notes.extend(static_feedback)

        feedback_str = "\n".join(feedback_notes)

        report = ReviewReport(
            module_name=module_spec.module_name,
            approved=approved,
            score=score,
            feedback=feedback_str,
            retry_count=retry_count,
            execution_result=exec_result,
            batch_id=batch_id,
        )

        if approved:
            self.emit_event(
                event_type="module_approved",
                batch_id=batch_id,
                module_name=module_spec.module_name,
                message=f"Module {module_spec.module_name} APPROVED (Score: {overall:.2f}, Tests: {exec_result.passed_tests}/{exec_result.total_tests}).",
                payload={"score": overall, "passed": True},
            )
        else:
            self.emit_event(
                event_type="review_feedback_emitted",
                batch_id=batch_id,
                module_name=module_spec.module_name,
                message=f"Module {module_spec.module_name} requires revision (Score: {overall:.2f}, Passed: {exec_result.passed}).",
                payload={"score": overall, "feedback": feedback_str},
            )

        return report

    def _analyze_static_quality(self, code: str) -> tuple[float, list[str]]:
        """Static AST evaluation of code style, docstrings, and typing."""
        notes = []
        score = 0.5

        try:
            tree = ast.parse(code)
            score += 0.2  # Parsed cleanly

            has_docstrings = False
            has_type_hints = False

            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if ast.get_docstring(node):
                        has_docstrings = True
                if isinstance(node, ast.FunctionDef):
                    if node.returns or any(arg.annotation for arg in node.args.args):
                        has_type_hints = True

            if has_docstrings:
                score += 0.15
            else:
                notes.append("Suggestion: Add docstrings to functions and classes.")

            if has_type_hints:
                score += 0.15
            else:
                notes.append("Suggestion: Add explicit type annotations.")

        except SyntaxError as e:
            score = 0.1
            notes.append(f"Syntax error detected: {e}")
        except Exception as e:
            score = 0.3
            notes.append(f"Static analysis warning: {e}")

        return min(1.0, score), notes
