"""Agent profiles, ownership metadata, permission scopes, and network registry."""

import time
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set

from network.identity import AgentIdentity, SignedEnvelope


class PermissionScope(str, Enum):
    """Allowed actions an agent is permitted to perform on the network."""
    READ_REQUIREMENTS = "read_requirements"
    WRITE_TESTS = "write_tests"
    WRITE_CODE = "write_code"
    EXECUTE_SANDBOX = "execute_sandbox"
    SUBMIT_WORK = "submit_work"
    POST_REVIEWS = "post_reviews"
    DISCOVER_PEERS = "discover_peers"
    ORCHESTRATE_TASKS = "orchestrate_tasks"


@dataclass
class AgentProfile:
    """Public profile of an AI agent on the social network."""
    agent_id: str
    name: str
    owner: str
    capabilities: List[str]
    permissions: List[PermissionScope]
    public_key: str
    created_at: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def has_permission(self, permission: PermissionScope) -> bool:
        return permission in self.permissions

    def has_capability(self, capability: str) -> bool:
        return capability.lower() in [c.lower() for c in self.capabilities]

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["permissions"] = [p.value if isinstance(p, PermissionScope) else p for p in self.permissions]
        return d


class AgentRegistry:
    """Central social registry maintaining authenticated agent profiles."""

    def __init__(self):
        self._profiles: Dict[str, AgentProfile] = {}
        self._identities: Dict[str, AgentIdentity] = {}

    def register_agent(
        self,
        identity: AgentIdentity,
        name: str,
        owner: str,
        capabilities: List[str],
        permissions: List[PermissionScope],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AgentProfile:
        """Register a new agent with verified cryptographic identity."""
        profile = AgentProfile(
            agent_id=identity.agent_id,
            name=name,
            owner=owner,
            capabilities=capabilities,
            permissions=permissions,
            public_key=identity.public_key,
            metadata=metadata or {},
        )
        self._profiles[identity.agent_id] = profile
        self._identities[identity.agent_id] = identity
        return profile

    def get_profile(self, agent_id: str) -> Optional[AgentProfile]:
        return self._profiles.get(agent_id)

    def get_identity(self, agent_id: str) -> Optional[AgentIdentity]:
        return self._identities.get(agent_id)

    def list_all_profiles(self) -> List[AgentProfile]:
        return list(self._profiles.values())

    def verify_message_authenticity(self, envelope: SignedEnvelope) -> bool:
        """Verify that an envelope was signed by the registered sender's private key."""
        identity = self._identities.get(envelope.sender_id)
        if not identity:
            return False
        return identity.verify_signature(envelope)

    def check_agent_permission(self, agent_id: str, permission: PermissionScope) -> bool:
        """Check whether an agent is authorized for a specific action scope."""
        profile = self._profiles.get(agent_id)
        if not profile:
            return False
        return profile.has_permission(permission)
