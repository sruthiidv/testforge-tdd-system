"""Isolated sandbox executor for validating generated code against test suites."""

import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Optional

from tdd_system.models.schemas import CodeModule, ExecutionResult, TestModule


class SandboxTestRunner:
    """Executes tests against source code in an ephemeral, isolated temporary directory."""

    def __init__(self, timeout_seconds: float = 15.0):
        self.timeout_seconds = timeout_seconds

    def run_tests(
        self,
        test_module: TestModule,
        code_module: CodeModule,
        context_files: Optional[Dict[str, str]] = None,
    ) -> ExecutionResult:
        """Run pytest in a temporary sandbox directory with isolated PYTHONPATH."""
        start_time = time.time()

        with tempfile.TemporaryDirectory(prefix="tdd_sandbox_") as tmpdir:
            tmppath = Path(tmpdir)

            # 1. Write context files (dependencies already generated)
            if context_files:
                for rel_path, content in context_files.items():
                    f_path = tmppath / rel_path
                    f_path.parent.mkdir(parents=True, exist_ok=True)
                    f_path.write_text(content, encoding="utf-8")
                    self._ensure_init_py(f_path.parent, tmppath)

            # 2. Write current code module
            src_path = tmppath / code_module.file_path
            src_path.parent.mkdir(parents=True, exist_ok=True)
            src_path.write_text(code_module.code, encoding="utf-8")
            self._ensure_init_py(src_path.parent, tmppath)

            # 3. Write test file
            test_path = tmppath / test_module.test_file_path
            test_path.parent.mkdir(parents=True, exist_ok=True)
            test_path.write_text(test_module.test_code, encoding="utf-8")
            self._ensure_init_py(test_path.parent, tmppath)

            # 4. Create pytest.ini with pythonpath=.
            pytest_ini = tmppath / "pytest.ini"
            pytest_ini.write_text("[pytest]\npythonpath = .\n", encoding="utf-8")

            # 5. Execute pytest subprocess
            env = os.environ.copy()
            env["PYTHONPATH"] = str(tmppath) + os.pathsep + env.get("PYTHONPATH", "")

            cmd = [
                sys.executable,
                "-m",
                "pytest",
                str(test_path),
                "-o",
                "pythonpath=.",
                "-v",
                "--no-header",
                "--tb=short",
            ]

            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(tmppath),
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds,
                )
                duration = time.time() - start_time
                stdout = proc.stdout
                stderr = proc.stderr
                exit_code = proc.returncode

                # Parse pytest output
                total, passed, failed = self._parse_pytest_output(stdout, stderr)
                is_passed = (exit_code == 0) and (failed == 0) and (total > 0 or passed > 0)

                failure_tb = None
                if not is_passed:
                    failure_tb = stdout if stdout.strip() else stderr

                return ExecutionResult(
                    passed=is_passed,
                    total_tests=max(total, passed + failed),
                    passed_tests=passed,
                    failed_tests=failed if failed > 0 else (1 if not is_passed else 0),
                    stdout=stdout,
                    stderr=stderr,
                    duration_seconds=duration,
                    failure_traceback=failure_tb,
                )

            except subprocess.TimeoutExpired:
                duration = time.time() - start_time
                return ExecutionResult(
                    passed=False,
                    total_tests=1,
                    passed_tests=0,
                    failed_tests=1,
                    stdout="",
                    stderr="Test execution timed out after {self.timeout_seconds}s.",
                    duration_seconds=duration,
                    failure_traceback=f"TimeoutExpired: Execution exceeded {self.timeout_seconds}s.",
                )
            except Exception as e:
                duration = time.time() - start_time
                return ExecutionResult(
                    passed=False,
                    total_tests=1,
                    passed_tests=0,
                    failed_tests=1,
                    stdout="",
                    stderr=str(e),
                    duration_seconds=duration,
                    failure_traceback=f"Execution error: {e}",
                )

    def _ensure_init_py(self, dir_path: Path, root_path: Path) -> None:
        """Ensure __init__.py exists for Python package resolution."""
        curr = dir_path
        while curr >= root_path:
            init_file = curr / "__init__.py"
            if not init_file.exists():
                try:
                    init_file.write_text('"""Package marker."""\n', encoding="utf-8")
                except Exception:
                    pass
            if curr == root_path:
                break
            curr = curr.parent

    def _parse_pytest_output(self, stdout: str, stderr: str) -> tuple[int, int, int]:
        """Extract test counts from pytest stdout."""
        combined = stdout + "\n" + stderr
        # Match patterns like: "5 passed", "1 failed, 4 passed", "2 errors", etc.
        passed = 0
        failed = 0

        p_match = re.search(r"(\d+)\s+passed", combined)
        if p_match:
            passed = int(p_match.group(1))

        f_match = re.search(r"(\d+)\s+failed", combined)
        if f_match:
            failed += int(f_match.group(1))

        e_match = re.search(r"(\d+)\s+error", combined)
        if e_match:
            failed += int(e_match.group(1))

        # Check for individual test lines e.g. "test_x.py::test_y PASSED"
        if passed == 0 and failed == 0:
            passed = len(re.findall(r"::\w+\s+PASSED", combined))
            failed = len(re.findall(r"::\w+\s+FAILED", combined))

        total = passed + failed
        return total, passed, failed
