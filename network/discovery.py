"""Autonomous Peer Discovery Service for AI Agents."""

import logging
from dataclasses import dataclass
from typing import List, Optional

from network.profile import AgentProfile, AgentRegistry, PermissionScope
from network.trust_engine import TrustEngine

logger = logging.getLogger("network.discovery")


@dataclass
class DiscoveryResult:
    """Discovered agent profile with computed match score and reputation."""
    profile: AgentProfile
    reputation: float
    match_score: float
    is_active: bool = True


class AutonomousDiscoveryService:
    """Allows an agent to autonomously find, rank, and select the optimal peer for a task."""

    def __init__(self, registry: AgentRegistry, trust_engine: TrustEngine):
        self.registry = registry
        self.trust_engine = trust_engine

    def find_best_partner(
        self,
        required_capability: str,
        min_reputation: float = 30.0,
        required_permission: Optional[PermissionScope] = None,
    ) -> Optional[AgentProfile]:
        """Find the single top-ranked partner agent for a task requirement."""
        results = self.discover_partners(
            required_capability=required_capability,
            min_reputation=min_reputation,
            required_permission=required_permission,
            limit=1,
        )
        return results[0].profile if results else None

    def discover_partners(
        self,
        required_capability: str,
        min_reputation: float = 30.0,
        required_permission: Optional[PermissionScope] = None,
        limit: int = 5,
    ) -> List[DiscoveryResult]:
        """Query registry and reputation ledger to discover and rank eligible peer agents."""
        candidates = self.registry.list_all_profiles()
        req_cap_clean = required_capability.lower().strip()

        scored_results: List[DiscoveryResult] = []

        for prof in candidates:
            # 1. Ban & blacklist check
            if self.trust_engine.is_banned(prof.agent_id):
                continue

            # 2. Reputation threshold check
            rep = self.trust_engine.get_reputation(prof.agent_id)
            if rep < min_reputation:
                continue

            # 3. Permission check
            if required_permission and not prof.has_permission(required_permission):
                continue

            # 4. Capability matching
            matched = False
            for cap in prof.capabilities:
                if req_cap_clean in cap.lower() or cap.lower() in req_cap_clean:
                    matched = True
                    break

            if not matched:
                continue

            # 5. Composite Ranking: 70% Reputation + 30% Capability Match
            match_score = (rep * 0.70) + 30.0
            scored_results.append(
                DiscoveryResult(
                    profile=prof,
                    reputation=rep,
                    match_score=match_score,
                )
            )

        # Sort descending by match score
        scored_results.sort(key=lambda r: r.match_score, reverse=True)
        return scored_results[:limit]
