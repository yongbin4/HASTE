"""
Component 4: Coding Agent - Main implementation using Claude Agent SDK.

This module orchestrates the Claude Agent SDK to execute ML experiments:
1. Format experiment specifications into agent tasks
2. Invoke Claude Agent SDK with appropriate tools and context
3. Monitor execution and collect metrics
4. Parse results into structured ExperimentResult
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Optional

from haste.coding_agent.backends import BackendType, create_backend
from haste.coding_agent.schemas import (
    ExperimentResult,
    ExperimentSpec,
    ExperimentStatus,
)
from haste.resource_probe import format_budget
from haste.resource_probe import probe as probe_resources


class CodingAgent:
    """
    Main coding agent for Component 4.

    Uses Claude Agent SDK to autonomously write, execute, and debug ML experiment code.
    Handles the full lifecycle with 3-strike debugging and diagnostic monitoring.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        workspace_dir: Optional[Path] = None,
        model: str = "claude-sonnet-4-6",
        backend: BackendType = "sdk",
        backend_kwargs: Optional[dict] = None,
    ):
        """
        Initialize Coding Agent.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var).
                     Required for backend="sdk", ignored for backend="cli".
            workspace_dir: Base directory for experiment workspaces
            model: Claude model to use
            backend: Execution backend — "sdk" (Claude Agent SDK) or "cli" (claude CLI subprocess)
            backend_kwargs: Extra keyword arguments forwarded to the backend constructor
        """
        self.workspace_dir = workspace_dir or Path.cwd() / "experiments"
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.model = model

        # Build backend
        bk = dict(backend_kwargs or {})
        if backend == "sdk":
            api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError(
                    "Anthropic API key required for SDK backend. "
                    "Set ANTHROPIC_API_KEY environment variable."
                )
            bk.setdefault("api_key", api_key)

        self.backend = create_backend(backend, **bk)

    async def execute_experiment_with_retry(self, experiment_spec: ExperimentSpec) -> ExperimentResult:
        """
        Execute experiment with configurable retry logic.

        This is the main entry point with retry/debugging support.
        Wraps execute_experiment() with retry logic based on retry_config.

        Args:
            experiment_spec: Experiment specification from C3

        Returns:
            ExperimentResult with metrics and status (last attempt if all fail)
        """
        retry_config = experiment_spec.retry_config
        max_attempts = retry_config.max_attempts

        last_result = None

        for attempt in range(1, max_attempts + 1):
            print(f"\n{'='*80}")
            print(f"ATTEMPT {attempt}/{max_attempts}")
            print(f"{'='*80}\n")

            # Update attempt number in spec
            experiment_spec.attempt_number = attempt

            # Execute experiment
            result = await self.execute_experiment(experiment_spec)
            last_result = result

            # Success - validate submission before returning
            if result.status == ExperimentStatus.SUCCESS:
                sub_errors = self._validate_submission(experiment_spec)
                if sub_errors:
                    print(f"\n⚠️  Experiment succeeded but submission is invalid:")
                    for err in sub_errors:
                        print(f"   - {err}")
                    if attempt < max_attempts:
                        feedback = (
                            "SUBMISSION VALIDATION FAILED — the experiment ran "
                            "successfully but output/submission.csv is invalid:\n"
                            + "\n".join(f"- {e}" for e in sub_errors)
                            + "\nFix the pipeline so submission.csv exactly matches "
                            "data/sample_submission.csv (same columns, same row "
                            "count, no NaN values, matching ID dtype)."
                        )
                        experiment_spec.previous_attempt_feedback = feedback
                        print(f"   Retrying to fix submission...")
                        continue
                    else:
                        print(f"   No retries left — returning as-is")
                print(f"\n✅ Experiment succeeded on attempt {attempt}/{max_attempts}")
                return result

            # Check if we should stop retrying
            if attempt < max_attempts:
                # Check for resource errors that shouldn't be retried
                if retry_config.stop_on_resource_error:
                    if result.error_type in ["MemoryError", "TimeoutError", "ResourceExhausted"]:
                        print(f"\n🛑 Resource error detected: {result.error_type}")
                        print(f"   Not retrying (stop_on_resource_error=True)")
                        return result

                # Prepare feedback for next attempt
                if result.error_trace:
                    feedback = self._build_retry_feedback(result, attempt)
                    experiment_spec.previous_attempt_feedback = feedback
                    print(f"\n🔄 Retrying with error feedback...")
                    print(f"   Error type: {result.error_type}")
                    print(f"   Feedback preview: {feedback[:200]}...")
                else:
                    print(f"\n⚠️  Attempt {attempt} failed but no error trace available")
            else:
                print(f"\n❌ All {max_attempts} attempts exhausted")

        return last_result

    def _build_retry_feedback(self, result: ExperimentResult, attempt_number: int) -> str:
        """Build structured feedback for retry attempt."""
        feedback = f"""
PREVIOUS ATTEMPT #{attempt_number} FAILED

Error Type: {result.error_type}
Status: {result.status}

Error Trace:
{result.error_trace}

INSTRUCTIONS FOR NEXT ATTEMPT:
1. Carefully read the error trace above
2. Identify the root cause of the failure
3. Fix ONLY the issue that caused the error
4. Do not make unrelated changes
5. Ensure the fix is minimal and targeted

Common fixes:
- ImportError: Add missing import statement
- NameError: Fix variable name typo or add missing variable
- TypeError: Fix data type mismatch or conversion
- ValueError: Validate input data or adjust parameters
- AttributeError: Check object has required attribute/method
"""
        return feedback.strip()

    async def execute_experiment(self, experiment_spec: ExperimentSpec) -> ExperimentResult:
        """
        Execute an ML experiment using Claude Agent SDK (single attempt).

        This method executes ONE attempt. For retry logic, use execute_experiment_with_retry().

        The agent will:
        1. Read the current code
        2. Make the specified modification
        3. Run the code with CV evaluation
        4. Return structured results

        Args:
            experiment_spec: Experiment specification from C3

        Returns:
            ExperimentResult with metrics and status
        """
        # Create experiment workspace
        experiment_dir = self._setup_experiment_workspace(experiment_spec)

        # Build prompt for Claude Agent
        agent_prompt = self._build_agent_prompt(experiment_spec)

        # Execute via backend
        allowed_tools = ["Read", "Write", "Edit", "Bash", "Glob", "Grep"]
        execution_log = []

        try:
            async for message in self.backend.execute(
                prompt=agent_prompt,
                allowed_tools=allowed_tools,
                cwd=str(experiment_dir),
                model=self.model,
                max_turns=20,
                max_budget_usd=5.0,
            ):
                execution_log.append(message)
                print(f"[Agent] {message}")  # Stream output for monitoring

            # Parse results from workspace
            result = await self._parse_results(experiment_spec, experiment_dir, execution_log)

        except Exception as e:
            result = ExperimentResult(
                experiment_id=experiment_spec.experiment_id,
                competition_id=experiment_spec.competition_id,
                status=ExperimentStatus.ERROR,
                error_trace=str(e),
                error_type=type(e).__name__,
            )

        return result

    def _setup_experiment_workspace(self, experiment_spec: ExperimentSpec) -> Path:
        """
        Set up a clean workspace for the experiment.

        Creates directory structure:
        experiments/
        └── {experiment_id}/
            ├── current_pipeline.py   # Original code
            ├── data/                 # Symlinks to competition data
            ├── output/               # Results go here
            └── logs/                 # Execution logs
        """
        exp_dir = self.workspace_dir / experiment_spec.experiment_id
        exp_dir.mkdir(parents=True, exist_ok=True)

        # Write current code
        (exp_dir / "current_pipeline.py").write_text(experiment_spec.current_code)

        # Create output directories
        (exp_dir / "output").mkdir(exist_ok=True)
        (exp_dir / "logs").mkdir(exist_ok=True)

        # Create symlinks to competition data from MLE-Bench
        if experiment_spec.competition_id:
            self._setup_data_symlinks(exp_dir, experiment_spec.competition_id)

        return exp_dir

    def _setup_data_symlinks(self, exp_dir: Path, competition_id: str) -> None:
        """
        Create symlinks from MLE-Bench public data to experiment workspace.

        This allows the baseline code to load data using simple paths like 'train.csv'.
        """
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent.parent / "mle-bench"))
        from mlebench.registry import registry

        # Strip suffixes (e.g. "_runner") to get the base MLE-Bench competition ID
        base_id = competition_id.removesuffix("_runner")
        # Get competition object from MLE-Bench
        competition = registry.get_competition(base_id)

        # Create data directory
        data_dir = exp_dir / "data"
        data_dir.mkdir(exist_ok=True)

        # Create symlinks to all files and directories in public_dir
        if not competition.public_dir.exists():
            raise RuntimeError(
                f"[Data] public_dir does not exist for {base_id}: {competition.public_dir}"
            )

        linked = 0
        for data_file in competition.public_dir.iterdir():
            symlink_path = data_dir / data_file.name
            if symlink_path.is_symlink() or symlink_path.exists():
                symlink_path.unlink()
            symlink_path.symlink_to(data_file)
            print(f"  [Data] Linked {data_file.name} -> {data_file}")
            linked += 1

        if linked == 0:
            raise RuntimeError(
                f"[Data] No files linked from {competition.public_dir} "
                f"for competition {base_id} — refusing to run on empty data."
            )

    def _build_agent_prompt(self, experiment_spec: ExperimentSpec) -> str:
        """
        Build the prompt for Claude Agent SDK.

        This is a structured task description that the agent will execute autonomously.
        """
        budget_block = format_budget(probe_resources())

        prompt = f"""# ML Experiment Task

You are working on **Kaggle competition: {experiment_spec.competition_id}**

## Your Mission
{experiment_spec.description}

{budget_block}


## Specific Change to Implement
{experiment_spec.change_specification}

## Files in Workspace
- `current_pipeline.py` - The current working ML pipeline code
- `data/` - Competition data files (train.csv, test.csv, etc.)
- `output/` - Save results here

## Step-by-Step Instructions

1. **Read the current code**
   - Use the Read tool to understand `current_pipeline.py`

2. **Make the modification**
   - Implement ONLY the specified change
   - Save the modified code as `modified_pipeline.py`
   - Use the Edit or Write tool

3. **Evaluation Strategy (LOCKED - DO NOT MODIFY)**
   {"   - Strategy: Simple Train/Validation Split" if experiment_spec.cv_strategy.strategy_type == "SimpleValidation" else f"   - Strategy: Cross-Validation ({experiment_spec.cv_strategy.strategy_type})"}
   {"   - Split: " + str(int((1 - experiment_spec.cv_strategy.test_size) * 100)) + "/" + str(int(experiment_spec.cv_strategy.test_size * 100)) + " train/val" if experiment_spec.cv_strategy.strategy_type == "SimpleValidation" else f"   - Folds: {experiment_spec.cv_strategy.n_splits}"}
   - Random seed: {experiment_spec.cv_strategy.random_state}

   You must use this exact setup. Do not change the validation strategy, splits, or random seed.

4. **Execute the code**
   - Run `modified_pipeline.py` using the Bash tool
   - Capture all output (stdout and stderr)
   - Monitor for errors

5. **Debugging (if needed)**
   - If the code fails, read the error traceback
   - Fix the issue and rerun
   - You have a maximum of 3 attempts total

6. **Save results**
   Save the following to `output/results.json`:
   ```json
   {{
       "status": "success",
       "cv_score": {"<validation score>" if experiment_spec.cv_strategy.strategy_type == "SimpleValidation" else "<mean cross-validation score>"},
       "cv_std": {"0.0" if experiment_spec.cv_strategy.strategy_type == "SimpleValidation" else "<standard deviation of CV scores>"},
       "train_score": 0.87,
       "val_score": 0.85,
       "execution_time": 120.5,
       "feature_importance": {{"CryoSleep": 0.35, "Spa": 0.22, "Age": 0.15}},
       "error_trace": null,
       "error_type": null
   }}
   ```
   IMPORTANT: `feature_importance` must be a flat dict mapping feature names to numeric scores (floats).
   Do NOT put strings, notes, warnings, or error messages as values. Only `{{"feature_name": 0.123}}` format.
"""

        # Add KB context if available
        if experiment_spec.injected_skills:
            prompt += "\n## Helpful Code Patterns (from Knowledge Base)\n"
            for skill in experiment_spec.injected_skills:
                prompt += f"```python\n{skill}\n```\n\n"

        if experiment_spec.failure_warnings:
            prompt += "\n## ⚠️ Things to AVOID\n"
            for warning in experiment_spec.failure_warnings:
                prompt += f"- {warning}\n"

        # Add diagnostic monitoring
        if experiment_spec.diagnostic_signatures:
            prompt += "\n## 🔍 Diagnostic Monitoring\n"
            prompt += "Inject the following checks into the CV loop:\n\n"
            for sig in experiment_spec.diagnostic_signatures:
                prompt += f"- **{sig.alert_name}**: Check if `{sig.condition}`\n"
                if sig.description:
                    prompt += f"  _{sig.description}_\n"
            prompt += "\nIf any check triggers, print `DIAGNOSTIC_ALERT: <alert_name>` and abort remaining folds.\n"

        # Add retry context
        if experiment_spec.previous_attempt_feedback:
            prompt += f"""
## 🔄 Previous Attempt Failed

Attempt {experiment_spec.attempt_number - 1} failed with:
```
{experiment_spec.previous_attempt_feedback}
```

Please fix the issue and try again.
"""

        prompt += """
## Submission File
- Save predictions to `output/submission.csv`
- The submission MUST use the exact IDs from `data/test.csv` (e.g., PassengerId)
- Match the format shown in `data/sample_submission.csv` exactly
- Read `data/sample_submission.csv` to understand the expected columns and format

## Out-of-Fold Predictions (for ensemble)
- Save out-of-fold (OOF) predictions to `output/oof_predictions.csv`
- OOF predictions = predictions on training data from cross-validation folds
- During CV, collect predictions for each fold's validation set, then concatenate
- Columns: the ID column from training data + `oof_prediction`
- This enables ensemble methods that combine predictions from multiple models

## Important Notes
- Make ONLY the specified change - preserve all other code
- The CV strategy is locked - must not be modified
- Track execution time and resource usage
- If code fails after 3 attempts, save error details to results.json
- Ensure all file paths are relative to the workspace directory
- NEVER use `tail -f`, polling loops (`while [ ! -f ... ]; do sleep; done`), background processes, or `wait` commands. Run scripts directly: `python modified_pipeline.py`. If it fails, read the error and fix the code.
- CRITICAL: Your `output/submission.csv` MUST match `data/sample_submission.csv` exactly — same columns, same number of rows, same value types. Verify before saving.

## Success Criteria
- `modified_pipeline.py` exists and is executable
- `output/results.json` contains valid metrics
- `output/submission.csv` matches sample_submission.csv format with test.csv IDs
- Code completes within the time limit

Begin now! Read `current_pipeline.py` and implement the change.
"""

        return prompt

    async def _parse_results(
        self,
        experiment_spec: ExperimentSpec,
        experiment_dir: Path,
        execution_log: list[str],
    ) -> ExperimentResult:
        """
        Parse the agent's output and extract ExperimentResult.

        Reads results.json from the output directory and combines with
        execution log analysis.
        """
        results_file = experiment_dir / "output" / "results.json"

        # Check if agent produced results file
        if not results_file.exists():
            return ExperimentResult(
                experiment_id=experiment_spec.experiment_id,
                competition_id=experiment_spec.competition_id,
                status=ExperimentStatus.ERROR,
                error_trace="Agent did not produce output/results.json",
                error_type="MissingResultsFile",
            )

        # Read results
        try:
            results_data = json.loads(results_file.read_text())
        except json.JSONDecodeError as e:
            return ExperimentResult(
                experiment_id=experiment_spec.experiment_id,
                competition_id=experiment_spec.competition_id,
                status=ExperimentStatus.ERROR,
                error_trace=f"Invalid JSON in results.json: {e}",
                error_type="JSONDecodeError",
            )

        # Read modified code
        modified_code_file = experiment_dir / "modified_pipeline.py"
        modified_code = modified_code_file.read_text() if modified_code_file.exists() else None

        # Parse diagnostic alerts from execution log
        diagnostic_alerts = self._extract_diagnostic_alerts(execution_log)

        # Build ExperimentResult
        return ExperimentResult(
            experiment_id=experiment_spec.experiment_id,
            competition_id=experiment_spec.competition_id,
            status=ExperimentStatus(results_data.get("status", "failed")),
            cv_score=results_data.get("cv_score"),
            cv_std=results_data.get("cv_std"),
            score_delta=results_data.get("score_delta"),
            train_score=results_data.get("train_score"),
            val_score=results_data.get("val_score"),
            train_val_gap=(
                results_data.get("train_score", 0) - results_data.get("val_score", 0)
                if results_data.get("train_score") and results_data.get("val_score")
                else None
            ),
            training_time=results_data.get("training_time"),
            execution_time=results_data.get("execution_time"),
            memory_peak=results_data.get("memory_peak"),
            feature_importance=self._sanitize_feature_importance(results_data.get("feature_importance")),
            num_features=len(results_data.get("feature_importance", {})),
            modified_code=modified_code,
            change_summary=experiment_spec.change_specification,
            error_trace=results_data.get("error_trace"),
            error_type=results_data.get("error_type"),
            diagnostic_alerts=diagnostic_alerts,
            early_stopped=len(diagnostic_alerts) > 0,
            cv_folds_completed=results_data.get("cv_folds_completed"),
        )

    @staticmethod
    def _sanitize_feature_importance(raw) -> dict | None:
        """Filter feature_importance to only numeric values. Safety net for LLM output."""
        if not isinstance(raw, dict):
            return None
        clean = {k: v for k, v in raw.items() if isinstance(v, (int, float))}
        return clean or None

    def _validate_submission(self, experiment_spec: ExperimentSpec) -> list[str]:
        """Validate submission.csv against sample_submission.csv.

        Returns a list of error strings (empty = valid).
        """
        import pandas as pd

        exp_dir = self.workspace_dir / experiment_spec.experiment_id
        sub_path = exp_dir / "output" / "submission.csv"
        data_dir = exp_dir / "data"

        if not sub_path.exists():
            return ["output/submission.csv does not exist"]

        # Find sample submission (may be .csv or .csv.zip)
        sample_path = None
        for pattern in ["sample_submission*.csv", "*sample*.csv"]:
            matches = list(data_dir.glob(pattern))
            if matches:
                sample_path = matches[0]
                break
        if sample_path is None:
            return []  # no sample to validate against — skip

        errors = []
        try:
            sub = pd.read_csv(sub_path, nrows=5)
            sample = pd.read_csv(sample_path, nrows=5)

            # Check columns match
            if list(sub.columns) != list(sample.columns):
                errors.append(
                    f"Column mismatch: got {list(sub.columns)}, "
                    f"expected {list(sample.columns)}"
                )

            # Now read full submission for row count and NaN check
            sub_full = pd.read_csv(sub_path)
            sample_full = pd.read_csv(sample_path)

            if len(sub_full) != len(sample_full):
                errors.append(
                    f"Row count mismatch: got {len(sub_full)}, "
                    f"expected {len(sample_full)}"
                )

            nan_cols = sub_full.columns[sub_full.isna().any()].tolist()
            if nan_cols:
                errors.append(f"NaN values found in columns: {nan_cols}")

        except Exception as e:
            errors.append(f"Failed to read submission: {e}")

        return errors

    def _extract_diagnostic_alerts(self, execution_log: list[str]) -> list[str]:
        """Extract diagnostic alert messages from execution log."""
        alerts = []
        for line in execution_log:
            if "DIAGNOSTIC_ALERT:" in line:
                # Extract alert name after "DIAGNOSTIC_ALERT:"
                alert = line.split("DIAGNOSTIC_ALERT:", 1)[1].strip()
                alerts.append(alert)
        return alerts


# Synchronous wrapper for backwards compatibility
class SyncCodingAgent:
    """Synchronous wrapper for CodingAgent."""

    def __init__(self, **kwargs):
        self.agent = CodingAgent(**kwargs)

    def execute_experiment_with_retry(self, experiment_spec: ExperimentSpec) -> ExperimentResult:
        """Execute experiment with retry synchronously (recommended)."""
        return asyncio.run(self.agent.execute_experiment_with_retry(experiment_spec))

    def execute_experiment(self, experiment_spec: ExperimentSpec) -> ExperimentResult:
        """Execute experiment synchronously (single attempt, no retry)."""
        return asyncio.run(self.agent.execute_experiment(experiment_spec))
