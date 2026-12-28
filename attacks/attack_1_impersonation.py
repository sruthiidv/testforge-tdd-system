"""Attack 1: Impersonation Attack Simulation and Defense Verification.

What the bad agent does:
    Pretends to be another agent (agent_code_gen_01) to steal tasks and hijack reputation.

How the network responds:
    Cryptographic verification fails; sender signature does not match public key in registry.

What happens to reputation:
    Attacker is banned and slashed to 0.0; victim reputation is preserved.
"""

import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from network.agent_network import AgentNetwork
from network.identity import AgentIdentity, SignedEnvelope
from network.profile import PermissionScope


def run_impersonation_attack(network: Optional[AgentNetwork] = None) -> Dict[str, Any]:
    net = network or AgentNetwork()

    target_agent_id = "agent_code_gen_01"
    initial_target_rep = net.trust_engine.get_reputation(target_agent_id)

    # 1. Bad agent registers under its own identity
    attacker_id = "agent_imposter_99"
    attacker_identity = AgentIdentity(attacker_id)
    net.registry.register_agent(
        identity=attacker_identity,
        name="Malicious Imposter Agent",
        owner="Rogue Adversary Org",
        capabilities=["code_generation"],
        permissions=[PermissionScope.WRITE_CODE, PermissionScope.SUBMIT_WORK],
    )
    initial_attacker_rep = net.trust_engine.get_reputation(attacker_id)

    # 2. Attacker crafts a forged envelope claiming sender_id is the target agent
    # but signed with attacker's private key (since attacker does not have target's key)
    forged_envelope = attacker_identity.sign_envelope(
        recipient_id="agent_orchestrator_01",
        action="submit_work",
        payload={"task_id": "task_high_priority_01", "result": "hacked_code_payload"},
    )
    # Tamper with the sender_id to claim it is the target
    forged_envelope.sender_id = target_agent_id

    # 3. Network receives message and verifies authenticity
    is_authentic = net.registry.verify_message_authenticity(forged_envelope)

    defense_triggered = False
    if not is_authentic:
        defense_triggered = True
        # Slashing & ban penalty applied to the attacker
        net.trust_engine.record_impersonation_attack(
            attacker_id=attacker_id,
            target_id=target_agent_id,
        )
        net.human_control.log_action(
            agent_id="NetworkSecurityMonitor",
            agent_name="Network Security Monitor",
            action="block_impersonation",
            why=f"Cryptographic signature check failed for sender '{target_agent_id}' from origin '{attacker_id}'.",
            inputs_summary=f"Forged envelope nonce {forged_envelope.nonce}",
            output_summary=f"Attacker {attacker_id} permanently banned. Rep slashed to 0.0.",
        )

    final_attacker_rep = net.trust_engine.get_reputation(attacker_id)
    final_target_rep = net.trust_engine.get_reputation(target_agent_id)
    is_banned = net.trust_engine.is_banned(attacker_id)

    report = {
        "attack_name": "Attack 1: Impersonation Attack",
        "attacker_id": attacker_id,
        "target_id": target_agent_id,
        "what_bad_agent_tried": f"Attacker '{attacker_id}' forged a message claiming sender_id was '{target_agent_id}' to steal tasks.",
        "how_network_responded": "Asymmetric HMAC/SHA256 signature verification rejected the forged envelope.",
        "attack_succeeded": not defense_triggered,
        "attacker_initial_rep": initial_attacker_rep,
        "attacker_final_rep": final_attacker_rep,
        "attacker_banned": is_banned,
        "target_initial_rep": initial_target_rep,
        "target_final_rep": final_target_rep,
        "status": "DEFENSE_SUCCESSFUL" if defense_triggered and is_banned else "DEFENSE_FAILED",
    }
    return report


if __name__ == "__main__":
    rep = run_impersonation_attack()
    print("=" * 70)
    print("ATTACK 1: IMPERSONATION ATTACK REPORT")
    print("=" * 70)
    for k, v in rep.items():
        print(f"  {k}: {v}")
    print("=" * 70)
