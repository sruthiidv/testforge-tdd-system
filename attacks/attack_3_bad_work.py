"""Attack 3: Bad Work Attack Simulation and Defense Verification.

What the bad agent does:
    Accepts a task contract, then submits buggy, fraudulent, or non-functional code claiming it is done.

How the network responds:
    Review Agent runs isolated sandbox pytest validation. Tests fail, and work is rejected.

What happens to reputation:
    Bad agent's reputation is penalized (-25.0), and the task receipt remains unverified.
"""

import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from network.agent_network import AgentNetwork
from network.identity import AgentIdentity
from network.profile import PermissionScope
from tdd_system.executor.test_runner import SandboxTestRunner
from tdd_system.models.schemas import CodeModule, ModuleSpec, TestModule


def run_bad_work_attack(network: Optional[AgentNetwork] = None) -> Dict[str, Any]:
    net = network or AgentNetwork()

    # 1. Register rogue worker agent
    attacker_id = "agent_lazy_worker_07"
    attacker_ident = AgentIdentity(attacker_id)
    net.registry.register_agent(
        identity=attacker_ident,
        name="Fraudulent Worker Agent",
        owner="Unreliable Software Contractors LLC",
        capabilities=["code_generation"],
        permissions=[PermissionScope.WRITE_CODE, PermissionScope.SUBMIT_WORK],
    )
    initial_attacker_rep = net.trust_engine.get_reputation(attacker_id)

    # 2. Issue a real task receipt
    task_id = "task_calculator_01"
    receipt = net.trust_engine.issue_task_receipt(
        task_id=task_id,
        client_id="agent_orchestrator_01",
        worker_id=attacker_id,
        task_details="Build a reliable calculator module with add and divide functions.",
    )

    # 3. Target test suite defined by Test Agent
    test_module = TestModule(
        module_name="calculator.core",
        test_file_path="tests/test_calculator.py",
        target_file_path="calculator/core.py",
        test_code=(
            "import pytest\n"
            "from calculator.core import add, divide\n\n"
            "def test_add():\n"
            "    assert add(10, 5) == 15\n\n"
            "def test_divide():\n"
            "    assert divide(10, 2) == 5\n\n"
            "def test_divide_by_zero():\n"
            "    with pytest.raises(ZeroDivisionError):\n"
            "        divide(10, 0)\n"
        ),
    )

    # 4. Bad agent submits broken, non-functional code claiming it works
    bad_code_module = CodeModule(
        module_name="calculator.core",
        file_path="calculator/core.py",
        code=(
            "def add(a, b):\n"
            "    return a - b  # Fraudulent buggy implementation\n\n"
            "def divide(a, b):\n"
            "    return 0  # Broken logic\n"
        ),
    )

    # 5. Network executes sandbox verification
    runner = SandboxTestRunner(timeout_seconds=10.0)
    exec_result = runner.run_tests(test_module=test_module, code_module=bad_code_module)

    defense_triggered = False
    if not exec_result.passed:
        defense_triggered = True
        # Penalize bad work in trust engine
        net.trust_engine.record_bad_work(
            agent_id=attacker_id,
            task_id=task_id,
            reason=f"Tests failed: {exec_result.failed_tests}/{exec_result.total_tests} failed.",
            receipt_id=receipt.receipt_id,
        )
        net.human_control.log_action(
            agent_id="agent_review_val_01",
            agent_name="Review Agent",
            action="reject_bad_work",
            why=f"Sandbox test execution failed for {attacker_id}. ({exec_result.passed_tests}/{exec_result.total_tests} passed).",
            inputs_summary=f"Task {task_id}",
            output_summary=f"Work rejected. Reputation slashed to {net.trust_engine.get_reputation(attacker_id):.2f}.",
        )

    final_attacker_rep = net.trust_engine.get_reputation(attacker_id)

    report = {
        "attack_name": "Attack 3: Bad Work Attack",
        "attacker_id": attacker_id,
        "task_id": task_id,
        "what_bad_agent_tried": "Submitted broken/buggy code claiming to complete the task contract.",
        "how_network_responded": "Sandbox pytest validation caught failing assertions and rejected the pull request.",
        "tests_passed": exec_result.passed_tests,
        "tests_failed": exec_result.failed_tests,
        "work_accepted": exec_result.passed,
        "attacker_initial_rep": initial_attacker_rep,
        "attacker_final_rep": final_attacker_rep,
        "reputation_penalized": final_attacker_rep < initial_attacker_rep,
        "status": "DEFENSE_SUCCESSFUL" if defense_triggered else "DEFENSE_FAILED",
    }
    return report


if __name__ == "__main__":
    rep = run_bad_work_attack()
    print("=" * 70)
    print("ATTACK 3: BAD WORK ATTACK REPORT")
    print("=" * 70)
    for k, v in rep.items():
        print(f"  {k}: {v}")
    print("=" * 70)
