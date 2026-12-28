"""Trust and Reputation Engine: Bayesian scores, cryptographic task receipts, and Sybil resistance."""

import hashlib
import json
import secrets
import time
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class ReputationEventType(str, Enum):
    TASK_COMPLETED_SUCCESS = "task_completed_success"
    TASK_WORK_FAILED = "task_work_failed"
    IMPERSONATION_DETECTED = "impersonation_detected"
    FAKE_REVIEW_ATTEMPT = "fake_review_attempt"
    UNAUTHORIZED_ACTION = "unauthorized_action"
    PEER_REVIEW_POSITIVE = "peer_review_positive"


@dataclass
class TaskReceipt:
    """Cryptographic single-use receipt proving real collaboration on a verified task."""
    receipt_id: str
    task_id: str
    client_id: str
    worker_id: str
    task_hash: str
    created_at: float = field(default_factory=time.time)
    completed: bool = False
    spent_for_review: bool = False
    signature: str = ""

    def compute_hash(self) -> str:
        data = f"{self.receipt_id}:{self.task_id}:{self.client_id}:{self.worker_id}:{self.task_hash}:{self.created_at}"
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ReputationLogEntry:
    """Immutable audit entry for any reputation change."""
    timestamp: float
    agent_id: str
    delta: float
    new_score: float
    event_type: ReputationEventType
    reason: str
    receipt_id: Optional[str] = None
    initiator_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["event_type"] = self.event_type.value if isinstance(self.event_type, ReputationEventType) else str(self.event_type)
        return d


class TrustEngine:
    """Manages agent reputation ledgers, cryptographic task receipts, and anti-cheat validation."""

    DEFAULT_INITIAL_REPUTATION = 50.0
    MIN_SCORE = 0.0
    MAX_SCORE = 100.0

    def __init__(self):
        self._reputation: Dict[str, float] = {}
        self._receipts: Dict[str, TaskReceipt] = {}
        self._audit_log: List[ReputationLogEntry] = []
        self._banned_agents: Set[str] = set()

    def get_reputation(self, agent_id: str) -> float:
        if agent_id in self._banned_agents:
            return 0.0
        return self._reputation.get(agent_id, self.DEFAULT_INITIAL_REPUTATION)

    def is_banned(self, agent_id: str) -> bool:
        return agent_id in self._banned_agents

    def issue_task_receipt(self, task_id: str, client_id: str, worker_id: str, task_details: str) -> TaskReceipt:
        """Issue a cryptographic receipt when a task contract is formed."""
        task_hash = hashlib.sha256(task_details.encode("utf-8")).hexdigest()
        receipt = TaskReceipt(
            receipt_id=f"rcpt_{secrets.token_hex(8)}",
            task_id=task_id,
            client_id=client_id,
            worker_id=worker_id,
            task_hash=task_hash,
            completed=False,
            spent_for_review=False,
        )
        receipt.signature = receipt.compute_hash()
        self._receipts[receipt.receipt_id] = receipt
        return receipt

    def complete_task_receipt(self, receipt_id: str) -> bool:
        """Mark task receipt as successfully verified and completed."""
        receipt = self._receipts.get(receipt_id)
        if not receipt:
            return False
        receipt.completed = True
        return True

    def submit_review(
        self,
        reviewer_id: str,
        reviewed_id: str,
        rating: float,  # 1.0 (positive) to -1.0 (negative)
        receipt_id: str,
        feedback: str = "",
    ) -> Tuple[bool, str]:
        """Submit a peer review. Must be backed by an unspent completed TaskReceipt."""
        # Check if reviewer is banned
        if self.is_banned(reviewer_id):
            return False, f"Reviewer {reviewer_id} is banned."

        # Sybil / Self-Review check
        if reviewer_id == reviewed_id:
            self._apply_penalty(
                reviewer_id,
                delta=-30.0,
                event_type=ReputationEventType.FAKE_REVIEW_ATTEMPT,
                reason="Attempted self-review collusion detected.",
            )
            return False, "Self-reviews are prohibited and penalized."

        # Receipt existence check
        receipt = self._receipts.get(receipt_id)
        if not receipt:
            self._apply_penalty(
                reviewer_id,
                delta=-20.0,
                event_type=ReputationEventType.FAKE_REVIEW_ATTEMPT,
                reason=f"Attempted review with non-existent receipt {receipt_id}.",
            )
            return False, "Invalid / non-existent task receipt. Unsolicited reviews rejected."

        # Receipt party match check (permits mutual peer reviews between collaborating parties)
        parties = {receipt.client_id, receipt.worker_id}
        if reviewer_id not in parties or reviewed_id not in parties:
            self._apply_penalty(
                reviewer_id,
                delta=-25.0,
                event_type=ReputationEventType.FAKE_REVIEW_ATTEMPT,
                reason=f"Receipt {receipt_id} does not match collaboration between {reviewer_id} and {reviewed_id}.",
            )
            return False, "Receipt does not match reviewing parties."

        # Receipt completion check
        if not receipt.completed:
            return False, "Cannot review incomplete task."

        # Double-spending receipt check
        if receipt.spent_for_review:
            self._apply_penalty(
                reviewer_id,
                delta=-25.0,
                event_type=ReputationEventType.FAKE_REVIEW_ATTEMPT,
                reason=f"Receipt {receipt_id} was already spent for a prior review (double-spending attack).",
            )
            return False, "Task receipt already spent. Duplicate reviews rejected."

        # Mark receipt as spent
        receipt.spent_for_review = True

        # Weight review by reviewer's own reputation (Bayesian weighting)
        reviewer_rep = self.get_reputation(reviewer_id) / 100.0
        delta = rating * 8.0 * max(0.2, reviewer_rep)

        curr = self.get_reputation(reviewed_id)
        new_score = max(self.MIN_SCORE, min(self.MAX_SCORE, curr + delta))
        self._reputation[reviewed_id] = new_score

        self._audit_log.append(
            ReputationLogEntry(
                timestamp=time.time(),
                agent_id=reviewed_id,
                delta=delta,
                new_score=new_score,
                event_type=ReputationEventType.PEER_REVIEW_POSITIVE if delta >= 0 else ReputationEventType.TASK_WORK_FAILED,
                reason=f"Verified review by {reviewer_id}: {feedback}",
                receipt_id=receipt_id,
                initiator_id=reviewer_id,
            )
        )
        return True, "Review successfully verified and recorded."

    def record_successful_work(self, agent_id: str, task_id: str, receipt_id: Optional[str] = None) -> float:
        """Reward agent for verified high-quality work with asymptotic diminishing returns."""
        curr = self.get_reputation(agent_id)
        # Diminishing returns: delta = 5 * (1 - curr/100)
        delta = 5.0 * (1.0 - (curr / 100.0))
        new_score = max(self.MIN_SCORE, min(self.MAX_SCORE, curr + delta))
        self._reputation[agent_id] = new_score

        self._audit_log.append(
            ReputationLogEntry(
                timestamp=time.time(),
                agent_id=agent_id,
                delta=delta,
                new_score=new_score,
                event_type=ReputationEventType.TASK_COMPLETED_SUCCESS,
                reason=f"Task {task_id} passed sandbox review.",
                receipt_id=receipt_id,
            )
        )
        return new_score

    def record_bad_work(self, agent_id: str, task_id: str, reason: str, receipt_id: Optional[str] = None) -> float:
        """Penalize agent for submitting failing, buggy, or fraudulent work."""
        return self._apply_penalty(
            agent_id=agent_id,
            delta=-25.0,
            event_type=ReputationEventType.TASK_WORK_FAILED,
            reason=f"Failed task {task_id}: {reason}",
            receipt_id=receipt_id,
        )

    def record_impersonation_attack(self, attacker_id: str, target_id: str) -> float:
        """Immediate ban and total reputation slash for signature forgery / impersonation."""
        self._banned_agents.add(attacker_id)
        return self._apply_penalty(
            agent_id=attacker_id,
            delta=-100.0,
            event_type=ReputationEventType.IMPERSONATION_DETECTED,
            reason=f"Cryptographic signature forgery detected pretending to be {target_id}.",
        )

    def _apply_penalty(
        self,
        agent_id: str,
        delta: float,
        event_type: ReputationEventType,
        reason: str,
        receipt_id: Optional[str] = None,
    ) -> float:
        curr = self.get_reputation(agent_id)
        new_score = max(self.MIN_SCORE, min(self.MAX_SCORE, curr + delta))
        self._reputation[agent_id] = new_score

        self._audit_log.append(
            ReputationLogEntry(
                timestamp=time.time(),
                agent_id=agent_id,
                delta=delta,
                new_score=new_score,
                event_type=event_type,
                reason=reason,
                receipt_id=receipt_id,
            )
        )
        return new_score

    def get_audit_log(self, agent_id: Optional[str] = None) -> List[ReputationLogEntry]:
        if agent_id:
            return [e for e in self._audit_log if e.agent_id == agent_id]
        return list(self._audit_log)
