"""Unit tests for Agent Network, Identity, Trust, Discovery, and Human Control."""

import pytest
from network.agent_network import AgentNetwork
from network.discovery import AutonomousDiscoveryService
from network.human_control import EmergencyStopException, HumanControlSystem
from network.identity import AgentIdentity, SignedEnvelope
from network.profile import AgentProfile, AgentRegistry, PermissionScope
from network.trust_engine import ReputationEventType, TrustEngine


def test_agent_identity_and_signing():
    ident = AgentIdentity("test_agent_01")
    env = ident.sign_envelope(
        recipient_id="test_agent_02",
        action="ping",
        payload={"msg": "hello"},
    )
    assert env.sender_id == "test_agent_01"
    assert env.recipient_id == "test_agent_02"
    assert len(env.signature) == 64
    assert ident.verify_signature(env) is True

    # Tampering with payload
    tampered_env = SignedEnvelope(
        sender_id=env.sender_id,
        recipient_id=env.recipient_id,
        action=env.action,
        payload={"msg": "tampered"},
        timestamp=env.timestamp,
        nonce=env.nonce,
        signature=env.signature,
    )
    assert ident.verify_signature(tampered_env) is False


def test_registry_and_permissions():
    registry = AgentRegistry()
    ident = AgentIdentity("worker_01")
    prof = registry.register_agent(
        identity=ident,
        name="Worker 1",
        owner="Alice",
        capabilities=["python", "test_generation"],
        permissions=[PermissionScope.WRITE_TESTS],
    )
    assert prof.has_capability("python") is True
    assert prof.has_capability("rust") is False
    assert prof.has_permission(PermissionScope.WRITE_TESTS) is True
    assert prof.has_permission(PermissionScope.WRITE_CODE) is False


def test_trust_engine_receipts_and_reviews():
    trust = TrustEngine()
    r = trust.issue_task_receipt("t1", "client_a", "worker_b", "Task 1 details")
    assert r.completed is False
    assert trust.get_reputation("worker_b") == 50.0

    trust.complete_task_receipt(r.receipt_id)
    ok, msg = trust.submit_review("client_a", "worker_b", 1.0, r.receipt_id, "Great work")
    assert ok is True
    assert trust.get_reputation("worker_b") > 50.0

    # Double spend attempt
    ok2, msg2 = trust.submit_review("client_a", "worker_b", 1.0, r.receipt_id, "Duplicate")
    assert ok2 is False
    assert "already spent" in msg2


def test_autonomous_discovery():
    registry = AgentRegistry()
    trust = TrustEngine()
    discovery = AutonomousDiscoveryService(registry, trust)

    id1 = AgentIdentity("agent_1")
    id2 = AgentIdentity("agent_2")
    registry.register_agent(id1, "Agent 1", "Org", ["tdd_test_generation"], [PermissionScope.WRITE_TESTS])
    registry.register_agent(id2, "Agent 2", "Org", ["code_generation"], [PermissionScope.WRITE_CODE])

    partner = discovery.find_best_partner("tdd_test_generation")
    assert partner is not None
    assert partner.agent_id == "agent_1"


def test_human_control_kill_switch():
    hc = HumanControlSystem()
    hc.log_action("a1", "Agent 1", "action_x", "Reason for action", "in", "out")
    assert len(hc.get_audit_trail()) == 1

    # Kill switch
    hc.kill_agent("a1", "Emergency stop test")
    with pytest.raises(EmergencyStopException):
        hc.assert_can_act("a1")

    hc.unkill_agent("a1")
    hc.assert_can_act("a1")  # Should not raise
