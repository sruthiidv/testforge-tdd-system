"""Interactive Live Testing Console for the AI Agent Network & TDD System."""

import asyncio
import os
import sys
import time

from attacks.attack_1_impersonation import run_impersonation_attack
from attacks.attack_2_fake_reviews import run_fake_reviews_attack
from attacks.attack_3_bad_work import run_bad_work_attack
from network.agent_network import AgentNetwork
from network.human_control import EmergencyStopException
from network.identity import AgentIdentity
from network.profile import PermissionScope

# ANSI Colors
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


async def interactive_menu():
    from tdd_system.config import SystemConfig
    config = SystemConfig()
    net = AgentNetwork(config=config)

    while True:
        print(f"\n{BOLD}{CYAN}================================================================={RESET}")
        print(f"{BOLD}{CYAN}          AI AGENT SOCIAL NETWORK & TDD LIVE TEST CONSOLE         {RESET}")
        print(f"{BOLD}  Active Provider:{RESET} {GREEN}{config.provider.upper()}{RESET} (Free Tier / Zero Cost)")
        print(f"{BOLD}{CYAN}================================================================={RESET}")
        print(f"  {BOLD}1.{RESET} 🤝 Run 3-Agent Collaborative TDD Task on Custom Requirement")
        print(f"  {BOLD}2.{RESET} 🔍 Test Autonomous Peer Discovery Service")
        print(f"  {BOLD}3.{RESET} 📊 Inspect Trust & Reputation Ledger")
        print(f"  {BOLD}4.{RESET} 🛡️  Simulate Attack 1: Impersonation Attack")
        print(f"  {BOLD}5.{RESET} 🛡️  Simulate Attack 2: Fake Reviews / Sybil Attack")
        print(f"  {BOLD}6.{RESET} 🛡️  Simulate Attack 3: Bad Work / Buggy Code Attack")
        print(f"  {BOLD}7.{RESET} 🛑 Test Emergency Human Kill-Switch / Circuit Breaker")
        print(f"  {BOLD}8.{RESET} 📜 View Full Explainability Audit Log ('Why' actions occurred)")
        print(f"  {BOLD}9.{RESET} 🚀 Run Full Automated End-to-End Hackathon Demo")
        print(f"  {BOLD}0.{RESET} ❌ Exit")
        print(f"{BOLD}{CYAN}================================================================={RESET}")

        try:
            choice = input(f"{BOLD}Select an option [0-9]: {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting live test console. Goodbye!")
            break

        if choice == "0":
            print("\nExiting live test console. Goodbye!")
            break

        elif choice == "1":
            print(f"\n{BOLD}Preset Examples:{RESET}")
            print("  [A] Task Queue with priority scheduler & retry policies")
            print("  [B] Token Bucket & sliding window Rate Limiter")
            print("  [C] LRU / TTL In-Memory Cache with eviction")
            print("  [D] Enter your own custom requirement text")
            sub = input(f"{BOLD}Choose [A/B/C/D]: {RESET}").strip().upper()

            if sub == "A":
                req = "Build an asynchronous task queue system with priority scheduling and retry policies"
            elif sub == "B":
                req = "Build a token bucket and sliding window rate limiter system"
            elif sub == "C":
                req = "Build an LRU cache system with TTL eviction"
            else:
                req = input(f"{BOLD}Enter requirement description: {RESET}").strip()
                if not req:
                    req = "Build a modular calculator system with expressions and arithmetic"

            print(f"\n{YELLOW}▶ Running 3-Agent Teamwork on:{RESET} '{req}'...")
            start_t = time.time()
            try:
                plan, report, repo, receipts = await net.execute_collaborative_task(req)
                elapsed = time.time() - start_t
                print(f"\n{GREEN}✔ Task Completed in {elapsed:.2f}s!{RESET}")
                print(f"  • Modules Verified: {report.approved_modules}/{report.total_modules} Approved")
                print(f"  • Output Directory: {repo['output_directory']}")
                print(f"  • Test it with: cd {repo['output_directory']} && pytest -v")
            except Exception as e:
                print(f"{MAGENTA}Task execution error:{RESET} {e}")

        elif choice == "2":
            cap = input(f"{BOLD}Enter capability to discover (e.g. 'tdd_test_generation', 'code_generation', 'sandbox_execution'): {RESET}").strip()
            if not cap:
                cap = "code_generation"
            results = net.discovery.discover_partners(cap)
            print(f"\n{BLUE}Autonomous Discovery Results for '{cap}':{RESET}")
            if not results:
                print("  No eligible agents found.")
            for r in results:
                print(f"  • {BOLD}{r.profile.name}{RESET} [{r.profile.agent_id}]")
                print(f"    Owner: {r.profile.owner} | Reputation: {r.reputation:.2f} | Match Score: {r.match_score:.2f}")

        elif choice == "3":
            print(f"\n{BLUE}Current Trust & Reputation Ledger:{RESET}")
            for prof in net.registry.list_all_profiles():
                rep = net.trust_engine.get_reputation(prof.agent_id)
                banned = f" {MAGENTA}[BANNED]{RESET}" if net.trust_engine.is_banned(prof.agent_id) else ""
                print(f"  • {prof.agent_id:<26} ({prof.name:<34}) : {BOLD}{rep:.2f} / 100.0{RESET}{banned}")

        elif choice == "4":
            print(f"\n{MAGENTA}▶ Launching Attack 1: Impersonation Attack...{RESET}")
            rep = run_impersonation_attack(net)
            print(f"  • Attacker: {rep['attacker_id']}")
            print(f"  • What happened: {rep['what_bad_agent_tried']}")
            print(f"  • Network Response: {rep['how_network_responded']}")
            print(f"  • Result: {GREEN}{rep['status']}{RESET} (Attacker Rep: {rep['attacker_final_rep']:.1f}, Banned: {rep['attacker_banned']})")

        elif choice == "5":
            print(f"\n{MAGENTA}▶ Launching Attack 2: Fake Reviews / Sybil Attack...{RESET}")
            rep = run_fake_reviews_attack(net)
            print(f"  • Attacker: {rep['attacker_id']} + {len(rep['sybil_accounts'])} Sybil puppets")
            print(f"  • What happened: {rep['what_bad_agent_tried']}")
            print(f"  • Network Response: {rep['how_network_responded']}")
            print(f"  • Result: {GREEN}{rep['status']}{RESET} (Self-Reviews Blocked: {rep['self_review_blocked']}, Double-Spend Blocked: {rep['double_spend_blocked']})")

        elif choice == "6":
            print(f"\n{MAGENTA}▶ Launching Attack 3: Bad Work / Buggy Code Attack...{RESET}")
            rep = run_bad_work_attack(net)
            print(f"  • Attacker: {rep['attacker_id']}")
            print(f"  • What happened: {rep['what_bad_agent_tried']}")
            print(f"  • Sandbox Pytest Result: {rep['tests_passed']} passed, {rep['tests_failed']} failed")
            print(f"  • Result: {GREEN}{rep['status']}{RESET} (Attacker Rep penalized to: {rep['attacker_final_rep']:.1f})")

        elif choice == "7":
            print(f"\n{YELLOW}▶ Human Emergency Kill-Switch Testing:{RESET}")
            target = "agent_code_gen_01"
            print(f"  1. Freezing agent: {target}")
            net.human_control.kill_agent(target, reason="Safety pause initiated by human operator.")
            try:
                net.human_control.assert_can_act(target)
            except EmergencyStopException as e:
                print(f"  {GREEN}✔ Block Confirmed:{RESET} {e}")

            print(f"  2. Unfreezing agent: {target}")
            net.human_control.unkill_agent(target)
            net.human_control.assert_can_act(target)
            print(f"  {GREEN}✔ Agent successfully restored to active service.{RESET}")

        elif choice == "8":
            trail = net.human_control.get_audit_trail()
            print(f"\n{BLUE}Explainability Audit Log ({len(trail)} total records):{RESET}")
            for r in trail[-5:]:
                ts = time.strftime("%H:%M:%S", time.localtime(r.timestamp))
                print(f"  [{ts}] {BOLD}{r.agent_name}{RESET} -> {r.action}")
                print(f"    {YELLOW}Why:{RESET} {r.why}")
                print(f"    {CYAN}Output:{RESET} {r.output_summary}\n")

        elif choice == "9":
            print(f"\n{GREEN}▶ Running Full Automated Hackathon Showcase...{RESET}\n")
            from run_hackathon_demo import main as demo_main
            await demo_main()


def main():
    asyncio.run(interactive_menu())


if __name__ == "__main__":
    main()
