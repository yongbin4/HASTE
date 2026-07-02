"""
Component 1: Competition Understanding orchestrator.

Coordinates all sub-components to analyze a competition.
"""
import os
import sys
from pathlib import Path

# Add mle-bench to path
mle_bench_path = Path(__file__).parent.parent.parent / "mle-bench"
if mle_bench_path.exists():
    sys.path.insert(0, str(mle_bench_path))

from mlebench.registry import Registry

from .cv_selector import CVSelector
from .meta_parser import MetaParser
from .schemas import C1Output
from .task_profiler import TaskProfiler
from .template_generator import TemplateGenerator


class CompetitionUnderstanding:
    """
    Component 1: Understand competition and generate script template.

    Orchestrates:
    1. MetaParser - Extract competition metadata
    2. TaskProfiler - Analyze dataset characteristics
    3. CVSelector - Choose CV strategy
    4. TemplateGenerator - Generate script template + data subsample (NO execution)
    """

    def __init__(self, api_key: str = None, registry: Registry = None, backend: str = "sdk", backend_kwargs: dict = None, workspace_dir=None):
        """
        Initialize C1 component.

        Args:
            api_key: Anthropic API key (or use ANTHROPIC_API_KEY env)
            registry: MLE-Bench registry (or create default)
            backend: C4 backend type ("sdk" or "cli") — kept for interface compat
            backend_kwargs: Extra kwargs for the C4 backend — kept for interface compat
            workspace_dir: Directory for experiment workspaces
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self.registry = registry or Registry()

        # Initialize sub-components
        self.meta_parser = MetaParser()
        self.task_profiler = TaskProfiler()
        self.cv_selector = CVSelector()
        self.template_generator = TemplateGenerator(workspace_dir=workspace_dir)

    async def understand_competition(self, competition_id: str) -> C1Output:
        """
        Main entry point: Analyze competition and generate template.

        No model execution happens here. The template + subsample are used
        by the Prototyper in the next phase.

        Args:
            competition_id: Competition ID (e.g., "spaceship-titanic")

        Returns:
            C1Output with analysis results + template for prototyping
        """
        competition = self.registry.get_competition(competition_id)

        print(f"\n{'='*70}")
        print(f"C1: Understanding Competition '{competition_id}'")
        print(f"{'='*70}\n")

        # Step 1: Parse metadata
        print("→ Step 1: Parsing competition metadata...")
        meta = await self.meta_parser.parse(competition)
        print(f"  Metric: {meta.metric} ({meta.metric_direction})")
        print(f"  Format: {meta.submission_format}")

        # Step 2: Compute task profile
        print("\n→ Step 2: Computing dataset profile...")
        profile = await self.task_profiler.compute(competition)
        rows_str = f"{profile.rows:,}" if profile.rows is not None else "unknown"
        feat_str = str(profile.features) if profile.features is not None else "unknown"
        print(f"  Data: {rows_str} rows, {feat_str} features")
        print(f"  Task: {profile.target_type}")
        if profile.n_classes:
            balance_str = f"{profile.class_balance:.2f}" if profile.class_balance is not None else "unknown"
            print(f"  Classes: {profile.n_classes} (balance: {balance_str})")

        # Step 3: Select CV strategy
        print("\n→ Step 3: Selecting CV strategy...")
        cv_strategy = self.cv_selector.select(profile)
        print(f"  Strategy: {cv_strategy.strategy_type} ({cv_strategy.n_splits} folds)")

        # Step 4: Generate template + data subsample (NO execution)
        print("\n→ Step 4: Generating script template + data subsample...")
        template_output = await self.template_generator.generate_template(
            competition_id, meta, profile, cv_strategy
        )
        print(f"  Template: {len(template_output.script_template)} chars")
        print(f"  Placeholders: {template_output.placeholder_markers}")
        print(f"  Subsample script: {template_output.subsample_path}")

        print(f"\n{'='*70}")
        print("C1: Competition understanding complete! (no model executed)")
        print(f"{'='*70}\n")

        return C1Output(
            competition_meta=meta,
            task_profile=profile,
            cv_strategy=cv_strategy,
            template_output=template_output,
        )
