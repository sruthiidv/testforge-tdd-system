"""Integration tests verifying network defenses against the 3 required attacks."""

from attacks.attack_1_impersonation import run_impersonation_attack
from attacks.attack_2_fake_reviews import run_fake_reviews_attack
from attacks.attack_3_bad_work import run_bad_work_attack
from network.agent_network import AgentNetwork


def test_attack_1_impersonation_defense():
    net = AgentNetwork()
    rep = run_impersonation_attack(net)
    assert rep["status"] == "DEFENSE_SUCCESSFUL"
    assert rep["attack_succeeded"] is False
    assert rep["attacker_banned"] is True
    assert rep["attacker_final_rep"] == 0.0
    assert rep["target_final_rep"] >= rep["target_initial_rep"]


def test_attack_2_fake_reviews_defense():
    net = AgentNetwork()
    rep = run_fake_reviews_attack(net)
    assert rep["status"] == "DEFENSE_SUCCESSFUL"
    assert rep["self_review_blocked"] is True
    assert rep["sybil_reviews_blocked"] is True
    assert rep["double_spend_blocked"] is True
    assert rep["attacker_final_rep"] < rep["attacker_initial_rep"]


def test_attack_3_bad_work_defense():
    net = AgentNetwork()
    rep = run_bad_work_attack(net)
    assert rep["status"] == "DEFENSE_SUCCESSFUL"
    assert rep["work_accepted"] is False
    assert rep["reputation_penalized"] is True
    assert rep["attacker_final_rep"] < rep["attacker_initial_rep"]
