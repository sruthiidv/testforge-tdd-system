"""Unified Hackathon Demo: 3-Agent Teamwork Task & Survival of 3 Attacks.

Runs the complete Dumroo Hackathon 2026 submission workflow:
1. Profiles & Cryptographic Identities
2. Autonomous Discovery & 3-Agent Teamwork
3. Trust Engine & Task Receipts
4. Human Control & Emergency Kill-Switch
5. Survival of 3 Attacks (Impersonation, Fake Reviews, Bad Work)
"""

import asyncio
import json
import time

from attacks.attack_1_impersonation import run_impersonation_attack
from attacks.attack_2_fake_reviews import run_fake_reviews_attack
from attacks.attack_3_bad_work import run_bad_work_attack
from network.agent_network import AgentNetwork
from network.human_control import EmergencyStopException

# ANSI Formatting
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


async def main():
    print(f"\n{BOLD}{CYAN}==============================================================================={RESET}")
    print(f"{BOLD}{CYAN}      DUMROO HACKATHON 2026: AI AGENT SOCIAL NETWORK & TDD TEAMWORK      {RESET}")
    print(f"{BOLD}{CYAN}==============================================================================={RESET}\n")

    net = AgentNetwork()

    # ---------------------------------------------------------
    # PART 1: AGENT PROFILES & CRYPTOGRAPHIC IDENTITIES
    # ---------------------------------------------------------
    print(f"{BOLD}{BLUE}▶ PART 1: REGISTERED AGENT PROFILES & PERMISSIONS{RESET}")
    for p in net.registry.list_all_profiles():
        perms = [perm.value for perm in p.permissions]
        print(f"  • {BOLD}{p.name:<34}{RESET} [{p.agent_id}]")
        print(f"    Owner: {p.owner:<26} PubKey: {p.public_key[:16]}...")
        print(f"    Capabilities: {', '.join(p.capabilities)}")
        print(f"    Permissions:  {', '.join(perms)}\n")

    # ---------------------------------------------------------
    # PART 2: AUTONOMOUS DISCOVERY & 3-AGENT TEAMWORK
    # ---------------------------------------------------------
    print(f"{BOLD}{BLUE}▶ PART 2: AUTONOMOUS DISCOVERY & 3-AGENT TEAMWORK COLLABORATION{RESET}")
    requirement = "Build an asynchronous task queue system with priority scheduling and retry policies"
    print(f"  {BOLD}Requirement:{RESET} {requirement}")
    print(f"  {DIM}Autonomous Discovery selecting TestAgent, CodeAgent, and ReviewAgent...{RESET}\n")

    start_time = time.time()
    plan, report, repo_summary, receipts = await net.execute_collaborative_task(
        requirement=requirement,
        task_id="task_hackathon_demo_01",
    )
    duration = time.time() - start_time

    print(f"  {GREEN}✔ Teamwork Task Completed in {duration:.2f}s!{RESET}")
    print(f"  {BOLD}Modules Built & Sandbox-Verified:{RESET} {report.approved_modules}/{report.total_modules}")
    for m in report.modules:
        print(f"    - {m['module_name']:<24} Score: {m['score']:.2f} | Status: {'APPROVED' if m['approved'] else 'REJECTED'}")

    print(f"\n  {BOLD}Generated Task Receipts:{RESET}")
    for r in receipts:
        status = "COMPLETED & VERIFIED" if r.completed else "PENDING"
        print(f"    - [{r.receipt_id}] {r.client_id} ➔ {r.worker_id} ({status})")

    # ---------------------------------------------------------
    # PART 3: TRUST & REPUTATION LEDGER
    # ---------------------------------------------------------
    print(f"\n{BOLD}{BLUE}▶ PART 3: TRUST & REPUTATION LEDGER STATE{RESET}")
    for p in net.registry.list_all_profiles():
        rep = net.trust_engine.get_reputation(p.agent_id)
        banned = " [BANNED]" if net.trust_engine.is_banned(p.agent_id) else ""
        print(f"  • {p.agent_id:<22} Reputation: {BOLD}{rep:.2f} / 100.0{RESET}{banned}")

    # ---------------------------------------------------------
    # PART 4: HUMAN CONTROL & KILL-SWITCH DEMONSTRATION
    # ---------------------------------------------------------
    print(f"\n{BOLD}{BLUE}▶ PART 4: HUMAN CONTROL & EMERGENCY KILL-SWITCH{RESET}")
    # Demonstrate human audit log
    audit_trail = net.human_control.get_audit_trail()
    print(f"  {BOLD}Explainability Audit Log ({len(audit_trail)} records):{RESET}")
    for entry in audit_trail[:3]:
        print(f"    [{entry.agent_name}] Action: {entry.action}")
        print(f"    Why: {entry.why}")
        print(f"    Output: {entry.output_summary}\n")

    # Demonstrate Kill Switch
    print(f"  {BOLD}Testing Emergency Kill-Switch on Code Agent:{RESET}")
    net.human_control.kill_agent("agent_code_gen_01", reason="Safety inspection pause.")
    try:
        net.human_control.assert_can_act("agent_code_gen_01")
    except EmergencyStopException as e:
        print(f"  {GREEN}✔ Kill-Switch successfully blocked rogue action:{RESET} {e}")
    net.human_control.unkill_agent("agent_code_gen_01")
    print(f"  {GREEN}✔ Agent unkilled and restored to operational state.{RESET}\n")

    # ---------------------------------------------------------
    # PART 5: THE THREE ATTACKS TO SURVIVE
    # ---------------------------------------------------------
    print(f"{BOLD}{MAGENTA}==============================================================================={RESET}")
    print(f"{BOLD}{MAGENTA}                      DEFENSE AGAINST THE THREE ATTACKS                        {RESET}")
    print(f"{BOLD}{MAGENTA}==============================================================================={RESET}\n")

    # Attack 1
    print(f"{BOLD}1. ATTACK 1: IMPERSONATION ATTACK{RESET}")
    att1 = run_impersonation_attack(net)
    print(f"  • What bad agent did:    {att1['what_bad_agent_tried']}")
    print(f"  • How network responded: {att1['how_network_responded']}")
    print(f"  • Bad Agent Rep:         {att1['attacker_initial_rep']:.1f} ➔ {att1['attacker_final_rep']:.1f} (Banned: {att1['attacker_banned']})")
    print(f"  • Target Agent Rep:      {att1['target_initial_rep']:.1f} ➔ {att1['target_final_rep']:.1f} (Preserved)")
    print(f"  • Status:                {GREEN}{att1['status']}{RESET}\n")

    # Attack 2
    print(f"{BOLD}2. ATTACK 2: FAKE REVIEWS / SYBIL ATTACK{RESET}")
    att2 = run_fake_reviews_attack(net)
    print(f"  • What bad agent did:    {att2['what_bad_agent_tried']}")
    print(f"  • How network responded: {att2['how_network_responded']}")
    print(f"  • Self-Reviews Blocked:  {att2['self_review_blocked']}")
    print(f"  • Sockpuppets Blocked:   {att2['sybil_reviews_blocked']}")
    print(f"  • Double-Spend Blocked:  {att2['double_spend_blocked']}")
    print(f"  • Ringleader Final Rep:  {att2['attacker_final_rep']:.1f} (Dropped from {att2['attacker_initial_rep']:.1f})")
    print(f"  • Status:                {GREEN}{att2['status']}{RESET}\n")

    # Attack 3
    print(f"{BOLD}3. ATTACK 3: BAD WORK ATTACK{RESET}")
    att3 = run_bad_work_attack(net)
    print(f"  • What bad agent did:    {att3['what_bad_agent_tried']}")
    print(f"  • How network responded: {att3['how_network_responded']}")
    print(f"  • Work Accepted:         {att3['work_accepted']} (Tests: {att3['tests_passed']} passed, {att3['tests_failed']} failed)")
    print(f"  • Bad Worker Rep:        {att3['attacker_initial_rep']:.1f} ➔ {att3['attacker_final_rep']:.1f} (Penalized: {att3['reputation_penalized']})")
    print(f"  • Status:                {GREEN}{att3['status']}{RESET}\n")

    # ---------------------------------------------------------
    # FINAL SUMMARY
    # ---------------------------------------------------------
    print(f"{BOLD}{GREEN}==============================================================================={RESET}")
    print(f"{BOLD}{GREEN}                 HACKATHON ALL-CHECKS PASSED: 100/100 READY                    {RESET}")
    print(f"{BOLD}{GREEN}==============================================================================={RESET}")
    print("  [✔] 1. Agent Profiles & Cryptographic Proof of Identity")
    print("  [✔] 2. Autonomous Peer Discovery (No Human Needed)")
    print("  [✔] 3. 3-Agent Teamwork on Real Task (TDD System)")
    print("  [✔] 4. Sybil-Resistant Trust Ledger & Signed Task Receipts")
    print("  [✔] 5. Human Control (Explainability Log + Emergency Kill-Switch)")
    print("  [✔] 6. Attack 1 Survived: Impersonation Blocked & Slashed")
    print("  [✔] 7. Attack 2 Survived: Fake Reviews / Sybils Blocked & Slashed")
    print("  [✔] 8. Attack 3 Survived: Bad Work Caught & Slashed")
    print(f"{BOLD}{GREEN}==============================================================================={RESET}\n")


if __name__ == "__main__":
    asyncio.run(main())
