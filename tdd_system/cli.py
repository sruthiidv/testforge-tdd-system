"""Interactive and scriptable Command Line Interface for Probabilistic TDD System."""

import argparse
import asyncio
import sys
import time
from typing import Optional

from tdd_system.config import SystemConfig
from tdd_system.models.schemas import PipelineEvent
from tdd_system.pipeline.runner import AsyncPipelineRunner

# ANSI Color codes for clean terminal output
BLUE = "\033[94m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def format_agent_badge(agent_name: str) -> str:
    if "Orchestrator" in agent_name:
        return f"{BLUE}[Orchestrator]{RESET}"
    elif "Test" in agent_name:
        return f"{YELLOW}[Test Agent ]{RESET}"
    elif "Code" in agent_name:
        return f"{GREEN}[Code Agent ]{RESET}"
    elif "Review" in agent_name:
        return f"{MAGENTA}[ReviewAgent]{RESET}"
    else:
        return f"{CYAN}[Pipeline   ]{RESET}"


def terminal_event_logger(event: PipelineEvent) -> None:
    badge = format_agent_badge(event.agent_name)
    batch_str = f"B#{event.batch_id}" if event.batch_id > 0 else "---"
    mod_str = f"[{event.module_name}]" if event.module_name != "root" else ""
    ts = time.strftime("%H:%M:%S", time.localtime(event.timestamp))

    print(f"{DIM}{ts}{RESET} {badge} {CYAN}{batch_str:<4}{RESET} {BOLD}{mod_str:<26}{RESET} {event.message}")


def parse_args(argv: Optional[list] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Probabilistic TDD Multi-Agent System: Orchestrator -> Test -> Code -> Review Parallel Pipeline",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "requirement",
        type=str,
        nargs="?",
        default="Build an asynchronous task queue system with priority scheduling and retry policy",
        help="The software requirement to implement via TDD.",
    )
    parser.add_argument(
        "--provider",
        type=str,
        default="offline",
        choices=["offline", "ollama", "groq", "gemini", "openrouter", "huggingface"],
        help="Free LLM provider or offline probabilistic simulator.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./generated_project",
        help="Directory to write the generated repository and test suites.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Base temperature for probabilistic sampling.",
    )
    parser.add_argument(
        "--candidates",
        type=int,
        default=2,
        help="Number of stochastic code candidates to generate per module.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=2,
        help="Batch size for concurrent processing.",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=3,
        help="Max refinement retry cycles for failing modules.",
    )

    return parser.parse_args(argv)


async def main_async(args: argparse.Namespace) -> int:
    print(f"\n{BOLD}{CYAN}========================================================================={RESET}")
    print(f"{BOLD}{CYAN}         PROBABILISTIC TDD MULTI-AGENT DEVELOPMENT SYSTEM                {RESET}")
    print(f"{BOLD}{CYAN}========================================================================={RESET}")
    print(f"{BOLD}Requirement:{RESET} {args.requirement}")
    print(f"{BOLD}Provider:{RESET}    {args.provider.upper()} (Zero-Cost / Free Tier)")
    print(f"{BOLD}Output Dir:{RESET}  {args.output_dir}")
    print(f"{BOLD}Temperature:{RESET} {args.temperature} | {BOLD}Batch Size:{RESET} {args.batch_size} | {BOLD}Candidates:{RESET} {args.candidates}\n")

    config = SystemConfig(
        provider=args.provider,
        output_dir=args.output_dir,
        temperature=args.temperature,
        n_candidates=args.candidates,
        batch_size=args.batch_size,
        max_retries=args.retries,
    )

    runner = AsyncPipelineRunner(config=config, event_callback=terminal_event_logger)

    try:
        plan, report, repo_summary = await runner.run(args.requirement)
    except Exception as e:
        print(f"\n{MAGENTA}Pipeline Execution Failed:{RESET} {e}", file=sys.stderr)
        return 1

    print(f"\n{BOLD}{GREEN}========================================================================={RESET}")
    print(f"{BOLD}{GREEN}                     EXECUTION COMPLETED SUCCESSFULLY                    {RESET}")
    print(f"{BOLD}{GREEN}========================================================================={RESET}")
    print(f"{BOLD}Total Duration:{RESET}    {report.duration_seconds:.2f} seconds")
    print(f"{BOLD}Batches Processed:{RESET} {report.total_batches}")
    print(f"{BOLD}Modules Built:{RESET}     {report.approved_modules} / {report.total_modules} Approved")
    print(f"{BOLD}Total Retries:{RESET}     {report.total_retries}")
    print(f"{BOLD}Output Directory:{RESET}  {repo_summary['output_directory']}")

    print(f"\n{BOLD}Generated Files:{RESET}")
    for f in repo_summary["written_files"]:
        print(f"  • {GREEN}{f}{RESET}")

    print(f"\n{BOLD}Module Verification Breakdown:{RESET}")
    for mod in report.modules:
        status = f"{GREEN}APPROVED{RESET}" if mod["approved"] else f"{YELLOW}NEEDS REVISION{RESET}"
        score = f"{mod['score']:.2f}"
        print(f"  [{status}] {mod['module_name']:<24} Score: {score} | Retries: {mod['retries']}")

    print(f"\n{CYAN}To run the generated test suite:{RESET}")
    print(f"  cd {args.output_dir} && pytest -v\n")

    return 0


def main():
    args = parse_args()
    exit_code = asyncio.run(main_async(args))
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
