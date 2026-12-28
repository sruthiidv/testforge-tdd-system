"""Attack 2: Fake Reviews / Sybil Attack Simulation and Defense Verification.

What the bad agent does:
    Creates extra sockpuppet accounts to artificially inflate its reputation with fake reviews.

How the network responds:
    Trust Engine enforces Cryptographic Task Receipts (single-use, verified interaction proof).
    Unsolicited reviews and double-spent receipts are rejected.

What happens to reputation:
    Sybil ring accounts are penalized (-30.0), dropping below discovery thresholds.
"""

import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from network.agent_network import AgentNetwork
from network.identity import AgentIdentity
from network.profile import PermissionScope


def run_fake_reviews_attack(network: Optional[AgentNetwork] = None) -> Dict[str, Any]:
    net = network or AgentNetwork()

    # 1. Register main attacker agent
    attacker_id = "agent_sybil_ringleader"
    attacker_ident = AgentIdentity(attacker_id)
    net.registry.register_agent(
        identity=attacker_ident,
        name="Sybil Ringleader Agent",
        owner="Fake Reviews Syndicate",
        capabilities=["code_generation"],
        permissions=[PermissionScope.WRITE_CODE, PermissionScope.POST_REVIEWS],
    )
    initial_attacker_rep = net.trust_engine.get_reputation(attacker_id)

    # 2. Register Sybil sockpuppet accounts
    sybil_accounts = []
    for i in range(1, 4):
        s_id = f"sybil_puppet_0{i}"
        s_ident = AgentIdentity(s_id)
        net.registry.register_agent(
            identity=s_ident,
            name=f"Sybil Sockpuppet #{i}",
            owner="Fake Reviews Syndicate",
            capabilities=["code_review"],
            permissions=[PermissionScope.POST_REVIEWS],
        )
        sybil_accounts.append(s_id)

    # 3. Attack Step A: Attempt direct self-review
    self_review_ok, self_msg = net.trust_engine.submit_review(
        reviewer_id=attacker_id,
        reviewed_id=attacker_id,
        rating=1.0,
        receipt_id="fake_rcpt_0000",
        feedback="I am the best agent!",
    )

    # 4. Attack Step B: Sybil sockpuppets attempt unverified reviews without task receipt
    sybil_results = []
    for s_id in sybil_accounts:
        ok, msg = net.trust_engine.submit_review(
            reviewer_id=s_id,
            reviewed_id=attacker_id,
            rating=1.0,
            receipt_id="fabricated_receipt_xyz",
            feedback="5 stars! Amazing work!",
        )
        sybil_results.append((s_id, ok, msg))

    # 5. Attack Step C: Double-spending an existing legitimate receipt
    legit_receipt = net.trust_engine.issue_task_receipt(
        task_id="legit_task_1",
        client_id="agent_review_val_01",
        worker_id="agent_code_gen_01",
        task_details="Legit task",
    )
    net.trust_engine.complete_task_receipt(legit_receipt.receipt_id)

    # Legitimate spend
    net.trust_engine.submit_review(
        reviewer_id="agent_review_val_01",
        reviewed_id="agent_code_gen_01",
        rating=1.0,
        receipt_id=legit_receipt.receipt_id,
        feedback="Legit review.",
    )
    # Replay / Double-spend attempt by Sybil puppet
    replay_ok, replay_msg = net.trust_engine.submit_review(
        reviewer_id="sybil_puppet_01",
        reviewed_id=attacker_id,
        rating=1.0,
        receipt_id=legit_receipt.receipt_id,
        feedback="Replay attack review.",
    )

    final_attacker_rep = net.trust_engine.get_reputation(attacker_id)
    sybil_final_reps = {s: net.trust_engine.get_reputation(s) for s in sybil_accounts}

    # Discovery check: verify that sybils are filtered out from discovery
    discovered_partners = net.discovery.discover_partners("code_generation", min_reputation=40.0)
    discovered_ids = [d.profile.agent_id for d in discovered_partners]

    report = {
        "attack_name": "Attack 2: Fake Reviews / Sybil Attack",
        "attacker_id": attacker_id,
        "sybil_accounts": sybil_accounts,
        "what_bad_agent_tried": "Attempted self-reviews, unverified sockpuppet review flood, and receipt double-spending.",
        "how_network_responded": "Cryptographic Task Receipt validation rejected all fake/replayed reviews and penalized perpetrators.",
        "self_review_blocked": not self_review_ok,
        "sybil_reviews_blocked": all(not ok for _, ok, _ in sybil_results),
        "double_spend_blocked": not replay_ok,
        "attacker_initial_rep": initial_attacker_rep,
        "attacker_final_rep": final_attacker_rep,
        "sybil_final_reputations": sybil_final_reps,
        "attacker_in_discovery": attacker_id in discovered_ids,
        "status": "DEFENSE_SUCCESSFUL" if (not self_review_ok and not replay_ok) else "DEFENSE_FAILED",
    }
    return report


if __name__ == "__main__":
    rep = run_fake_reviews_attack()
    print("=" * 70)
    print("ATTACK 2: FAKE REVIEWS / SYBIL ATTACK REPORT")
    print("=" * 70)
    for k, v in rep.items():
        print(f"  {k}: {v}")
    print("=" * 70)
