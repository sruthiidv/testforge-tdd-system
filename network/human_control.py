"""Human Control & Observability: Explainability Audit Log and Emergency Kill-Switch."""

import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Set


class EmergencyStopException(Exception):
    """Raised when an action is blocked by human emergency intervention."""
    pass


@dataclass
class AuditRecord:
    """Detailed explainability record documenting what an agent did and why."""
    record_id: str
    timestamp: float
    agent_id: str
    agent_name: str
    action: str
    why: str  # Explicit human-readable explanation of why this action was chosen
    inputs_summary: str
    output_summary: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class HumanControlSystem:
    """Provides real-time explainability audit trails and human emergency kill-switches."""

    def __init__(self):
        self._audit_records: List[AuditRecord] = []
        self._killed_agents: Set[str] = set()
        self._global_emergency_stop: bool = False
        self._kill_reasons: Dict[str, str] = {}

    def log_action(
        self,
        agent_id: str,
        agent_name: str,
        action: str,
        why: str,
        inputs_summary: str,
        output_summary: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditRecord:
        """Record an agent action with mandatory reasoning explanation."""
        record = AuditRecord(
            record_id=f"rec_{len(self._audit_records) + 1}",
            timestamp=time.time(),
            agent_id=agent_id,
            agent_name=agent_name,
            action=action,
            why=why,
            inputs_summary=inputs_summary,
            output_summary=output_summary,
            metadata=metadata or {},
        )
        self._audit_records.append(record)
        return record

    def trigger_global_emergency_stop(self, reason: str = "Human operator initiated global halt.") -> None:
        """Immediately freeze all agent activity across the entire network."""
        self._global_emergency_stop = True
        self._kill_reasons["__GLOBAL__"] = reason

    def lift_global_emergency_stop(self) -> None:
        """Resume normal network operations."""
        self._global_emergency_stop = False
        self._kill_reasons.pop("__GLOBAL__", None)

    def kill_agent(self, agent_id: str, reason: str = "Terminated by human operator.") -> None:
        """Instantly kill / suspend a specific agent."""
        self._killed_agents.add(agent_id)
        self._kill_reasons[agent_id] = reason

    def unkill_agent(self, agent_id: str) -> None:
        """Restore permissions for a previously suspended agent."""
        self._killed_agents.discard(agent_id)
        self._kill_reasons.pop(agent_id, None)

    def assert_can_act(self, agent_id: str) -> None:
        """Check whether the agent is permitted to execute, raising EmergencyStopException if blocked."""
        if self._global_emergency_stop:
            reason = self._kill_reasons.get("__GLOBAL__", "Global emergency halt active.")
            raise EmergencyStopException(f"[GLOBAL HALT] Agent {agent_id} blocked: {reason}")
        if agent_id in self._killed_agents:
            reason = self._kill_reasons.get(agent_id, "Agent terminated by operator.")
            raise EmergencyStopException(f"[AGENT TERMINATED] Agent {agent_id} blocked: {reason}")

    def get_audit_trail(self, agent_id: Optional[str] = None) -> List[AuditRecord]:
        if agent_id:
            return [r for r in self._audit_records if r.agent_id == agent_id]
        return list(self._audit_records)

    def get_status(self) -> Dict[str, Any]:
        return {
            "global_emergency_stop": self._global_emergency_stop,
            "killed_agents_count": len(self._killed_agents),
            "killed_agents": list(self._killed_agents),
            "total_audit_records": len(self._audit_records),
        }
