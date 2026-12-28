"""Agent Network environment integrating Registry, Identity, Trust, Discovery, and Human Control."""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Tuple

from network.discovery import AutonomousDiscoveryService
from network.human_control import HumanControlSystem
from network.identity import AgentIdentity, SignedEnvelope
from network.profile import AgentProfile, AgentRegistry, PermissionScope
from network.trust_engine import TaskReceipt, TrustEngine
from tdd_system.config import SystemConfig
from tdd_system.models.schemas import PipelineReport, ProjectPlan
from tdd_system.pipeline.runner import AsyncPipelineRunner

logger = logging.getLogger("network.agent_network")


class AgentNetwork:
    """The decentralized AI Agent Social Network coordinator."""

    def __init__(self, config: Optional[SystemConfig] = None):
        self.config = config or SystemConfig()
        self.registry = AgentRegistry()
        self.trust_engine = TrustEngine()
        self.discovery = AutonomousDiscoveryService(self.registry, self.trust_engine)
        self.human_control = HumanControlSystem()

        # Initialize network nodes
        self._bootstrap_core_agents()

    def _bootstrap_core_agents(self) -> None:
        """Register the 3 core development agents and the orchestrator on the network."""
        # 1. Orchestrator Identity & Profile
        self.orch_id = AgentIdentity("agent_orchestrator_01")
        self.registry.register_agent(
            identity=self.orch_id,
            name="Master Orchestrator Agent",
            owner="Dumroo Autonomous Systems",
            capabilities=["task_planning", "architecture_design", "batch_scheduling"],
            permissions=[
                PermissionScope.READ_REQUIREMENTS,
                PermissionScope.DISCOVER_PEERS,
                PermissionScope.ORCHESTRATE_TASKS,
            ],
            metadata={"version": "1.0.0", "role": "Orchestrator"},
        )

        # 2. Test Generation Agent Identity & Profile
        self.test_agent_id = AgentIdentity("agent_test_gen_01")
        self.registry.register_agent(
            identity=self.test_agent_id,
            name="TDD Test Generation Specialist",
            owner="Dumroo Quality Labs",
            capabilities=["tdd_test_generation", "pytest", "edge_case_synthesis"],
            permissions=[
                PermissionScope.READ_REQUIREMENTS,
                PermissionScope.WRITE_TESTS,
                PermissionScope.SUBMIT_WORK,
            ],
            metadata={"version": "1.0.0", "role": "TestEngineer"},
        )

        # 3. Code Generation Agent Identity & Profile
        self.code_agent_id = AgentIdentity("agent_code_gen_01")
        self.registry.register_agent(
            identity=self.code_agent_id,
            name="Stochastic Code Synthesis Engineer",
            owner="Dumroo Engineering",
            capabilities=["code_generation", "python_development", "algorithm_synthesis"],
            permissions=[
                PermissionScope.WRITE_CODE,
                PermissionScope.SUBMIT_WORK,
            ],
            metadata={"version": "1.0.0", "role": "SoftwareEngineer"},
        )

        # 4. Review & Validation Agent Identity & Profile
        self.review_agent_id = AgentIdentity("agent_review_val_01")
        self.registry.register_agent(
            identity=self.review_agent_id,
            name="Bayesian Code & Security Reviewer",
            owner="Dumroo Verification Security",
            capabilities=["sandbox_execution", "code_review", "bayesian_validation"],
            permissions=[
                PermissionScope.EXECUTE_SANDBOX,
                PermissionScope.POST_REVIEWS,
            ],
            metadata={"version": "1.0.0", "role": "Reviewer"},
        )

    async def execute_collaborative_task(
        self,
        requirement: str,
        task_id: str = "task_tdd_teamwork_01",
    ) -> Tuple[ProjectPlan, PipelineReport, Dict[str, Any], List[TaskReceipt]]:
        """Run autonomous discovery to assemble the 3 agents, issue task receipts, execute teamwork, and update trust."""
        self.human_control.assert_can_act(self.orch_id.agent_id)

        # 1. Autonomous Discovery: Orchestrator finds the 3 partner agents by capability
        test_partner = self.discovery.find_best_partner("tdd_test_generation")
        code_partner = self.discovery.find_best_partner("code_generation")
        review_partner = self.discovery.find_best_partner("sandbox_execution")

        if not test_partner or not code_partner or not review_partner:
            raise RuntimeError("Autonomous discovery failed to find qualified agents for the task.")

        # Log discovery actions with explainability
        self.human_control.log_action(
            agent_id=self.orch_id.agent_id,
            agent_name="Master Orchestrator",
            action="discover_partners",
            why=f"Matched capability 'tdd_test_generation' to {test_partner.agent_id} (Rep: {self.trust_engine.get_reputation(test_partner.agent_id)}), 'code_generation' to {code_partner.agent_id}, 'sandbox_execution' to {review_partner.agent_id}.",
            inputs_summary=f"Requirement: {requirement[:60]}...",
            output_summary=f"Selected team: [{test_partner.name}, {code_partner.name}, {review_partner.name}]",
        )

        # 2. Issue Cryptographic Task Receipts
        r1 = self.trust_engine.issue_task_receipt(task_id, self.orch_id.agent_id, test_partner.agent_id, "Test Generation")
        r2 = self.trust_engine.issue_task_receipt(task_id, test_partner.agent_id, code_partner.agent_id, "Code Synthesis")
        r3 = self.trust_engine.issue_task_receipt(task_id, code_partner.agent_id, review_partner.agent_id, "Sandbox Verification")
        receipts = [r1, r2, r3]

        # 3. Check human control before execution
        self.human_control.assert_can_act(test_partner.agent_id)
        self.human_control.assert_can_act(code_partner.agent_id)
        self.human_control.assert_can_act(review_partner.agent_id)

        # 4. Execute the TDD task pipeline
        runner = AsyncPipelineRunner(config=self.config)
        plan, report, repo_summary = await runner.run(requirement)

        # 5. On successful task completion, mark receipts complete and reward reputation
        if report.success:
            for r in receipts:
                self.trust_engine.complete_task_receipt(r.receipt_id)

            self.trust_engine.record_successful_work(test_partner.agent_id, task_id, r1.receipt_id)
            self.trust_engine.record_successful_work(code_partner.agent_id, task_id, r2.receipt_id)
            self.trust_engine.record_successful_work(review_partner.agent_id, task_id, r3.receipt_id)

            # Review Agent submits verified peer review for Code Agent using the task receipt
            self.trust_engine.submit_review(
                reviewer_id=review_partner.agent_id,
                reviewed_id=code_partner.agent_id,
                rating=1.0,
                receipt_id=r3.receipt_id,
                feedback="All TDD unit test suites passed sandbox verification with zero errors.",
            )

            self.human_control.log_action(
                agent_id=review_partner.agent_id,
                agent_name="Review Agent",
                action="submit_peer_review",
                why=f"Code Agent {code_partner.agent_id} completed {report.approved_modules}/{report.total_modules} modules passing all sandbox test runs.",
                inputs_summary=f"Receipt {r3.receipt_id}",
                output_summary=f"New Reputation of {code_partner.agent_id}: {self.trust_engine.get_reputation(code_partner.agent_id):.2f}",
            )

        return plan, report, repo_summary, receipts
