"""Unit tests for the isolated SandboxTestRunner."""

from tdd_system.executor.test_runner import SandboxTestRunner
from tdd_system.models.schemas import CodeModule, TestModule


def test_sandbox_runner_passing_test():
    runner = SandboxTestRunner(timeout_seconds=10.0)

    code_mod = CodeModule(
        module_name="calculator.math_ops",
        file_path="calculator/math_ops.py",
        code="def add(a: int, b: int) -> int:\n    return a + b\n",
    )

    test_mod = TestModule(
        module_name="calculator.math_ops",
        test_file_path="tests/test_math_ops.py",
        target_file_path="calculator/math_ops.py",
        test_code=(
            "import pytest\n"
            "from calculator.math_ops import add\n\n"
            "def test_add_positive():\n"
            "    assert add(2, 3) == 5\n\n"
            "def test_add_negative():\n"
            "    assert add(-1, -1) == -2\n"
        ),
    )

    res = runner.run_tests(test_module=test_mod, code_module=code_mod)
    assert res.passed is True
    assert res.passed_tests == 2
    assert res.failed_tests == 0
    assert res.total_tests == 2


def test_sandbox_runner_failing_test():
    runner = SandboxTestRunner(timeout_seconds=10.0)

    code_mod = CodeModule(
        module_name="calculator.math_ops",
        file_path="calculator/math_ops.py",
        code="def multiply(a: int, b: int) -> int:\n    return a + b  # Bug!\n",
    )

    test_mod = TestModule(
        module_name="calculator.math_ops",
        test_file_path="tests/test_math_ops.py",
        target_file_path="calculator/math_ops.py",
        test_code=(
            "from calculator.math_ops import multiply\n\n"
            "def test_multiply():\n"
            "    assert multiply(2, 3) == 6\n"
        ),
    )

    res = runner.run_tests(test_module=test_mod, code_module=code_mod)
    assert res.passed is False
    assert res.failed_tests >= 1
    assert res.failure_traceback is not None
