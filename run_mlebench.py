"""
Run HASTE on MLE-Bench competitions.

Architecture: a Meta-Agent orchestrates Domain Agents with a 3-tier skill hierarchy.

Usage:
    # Single competition
    python run_mlebench.py --competition-id spaceship-titanic --backend cli

    # Multiple competitions (meta-agent manages ordering + skill transfer)
    python run_mlebench.py --competition-list competitions.txt --backend cli

    # With options
    python run_mlebench.py --competition-id spaceship-titanic --backend cli --max-iterations 5
"""

import argparse
import asyncio
import sys
from datetime import datetime
from pathlib import Path

from appdirs import user_cache_dir
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Add mle-bench to path
sys.path.insert(0, str(Path(__file__).parent / "mle-bench"))

from mlebench.registry import registry

from haste.config import config

_CONDITION_LABELS = {
    "A": "legacy baseline (linear refinement loop)",
    "B": "prototype+commit only (no tiered refinement)",
    "C": "tiered refinement only (no prototyping)",
    "D": "full system",
    "E": "force-branch (always run top-2 at full fidelity)",
}


async def main():
    parser = argparse.ArgumentParser(description="Run HASTE on MLE-Bench competitions")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--competition-id",
        type=str,
        help="Single competition ID to run"
    )
    group.add_argument(
        "--competition-list",
        type=Path,
        help="Path to file with competition IDs (one per line)"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("mlebench_runs") / datetime.now().strftime("%Y%m%d_%H%M%S"),
        help="Output directory for results"
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(user_cache_dir()) / "mle-bench" / "data",
        help="MLE-Bench data directory"
    )
    parser.add_argument(
        "--backend",
        type=str,
        choices=["sdk", "cli"],
        default="sdk",
        help="C4 coding agent backend: 'sdk' (Agent SDK) or 'cli' (claude -p subprocess)"
    )
    parser.add_argument(
        "--claude-bin",
        type=str,
        default="claude",
        help="Path to claude CLI binary (only used with --backend cli)"
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=30,
        help="Total iteration budget per competition (split: winner ~15 + runner-up ~8, default: 30)"
    )
    parser.add_argument(
        "--condition",
        type=str,
        choices=["A", "B", "C", "D", "E"],
        default="D",
        help=(
            "Ablation condition: "
            "A=legacy baseline (linear refinement loop), "
            "B=prototype+commit only (no tiered refinement), "
            "C=tiered refinement only (no prototyping), "
            "D=full system (default), "
            "E=force-branch (always run top-2 at full fidelity)"
        ),
    )
    parser.add_argument(
        "--max-time-hours",
        type=float,
        default=None,
        help="Wall-clock time limit per competition in hours (default: from COMPETITION_TIME_LIMIT_HOURS config)",
    )
    parser.add_argument(
        "--skip-learnings",
        action="store_true",
        default=False,
        help="Disable learning production and skill promotion (for ablation runs)",
    )
    parser.add_argument(
        "--flat-skills",
        action="store_true",
        default=False,
        help="Load ALL skills into every agent regardless of domain (flat ablation condition)",
    )

    args = parser.parse_args()

    # Validate config
    try:
        config.validate()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set ANTHROPIC_API_KEY in your .env file")
        sys.exit(1)

    # Set MLE-Bench data directory
    global registry
    registry = registry.set_data_dir(args.data_dir)

    # Get list of competitions
    if args.competition_id:
        competition_ids = [args.competition_id]
    else:
        with open(args.competition_list) as f:
            competition_ids = [line.strip() for line in f if line.strip()]

    # Build backend kwargs
    backend_kwargs = {}
    if args.backend == "cli":
        backend_kwargs["claude_bin"] = args.claude_bin

    condition = args.condition
    print(f"Running HASTE on {len(competition_ids)} competition(s)")
    print(f"Output directory: {args.output_dir}")
    print(f"Skills directory: {config.SKILLS_DIR}")
    print(f"Condition: {condition} ({_CONDITION_LABELS[condition]})")

    # Run via MetaAgent
    from haste.meta_agent import MetaAgent
    from haste.skills.store import SkillStore

    skill_store = SkillStore(config.SKILLS_DIR)
    meta = MetaAgent(
        api_key=config.ANTHROPIC_API_KEY,
        skill_store=skill_store,
        backend=args.backend,
        backend_kwargs=backend_kwargs or None,
        flat_skills=args.flat_skills,
    )

    max_time_hours = args.max_time_hours or config.COMPETITION_TIME_LIMIT_HOURS
    print(f"Time limit per competition: {max_time_hours}h")

    summary = await meta.run_all(
        competition_ids=competition_ids,
        output_dir=args.output_dir,
        max_iterations=args.max_iterations,
        condition=condition,
        max_time_hours=max_time_hours,
        skip_learnings=args.skip_learnings,
    )

    # Print grading instructions
    submission_jsonl = args.output_dir / "submission.jsonl"
    print(f"\nTo grade submissions, run:")
    print(f"  cd mle-bench && mlebench grade --submission ../{submission_jsonl} --output-dir ../{args.output_dir}/grading")


if __name__ == "__main__":
    asyncio.run(main())
