"""
Generate and execute baseline pipeline.

Responsibility: Generate baseline code → execute via C4 → return scores
Input: CompetitionMeta, TaskProfile, CVStrategy
Output: BaselineScore
"""
from haste.coding_agent import CodingAgent, ExperimentSpec, RetryConfig
from haste.llm_client import call_llm

from .schemas import BaselineScore, CompetitionMeta, TaskProfile


class BaselineCalibrator:
    """Generate and execute minimal baseline."""

    def __init__(self, api_key: str = None, backend: str = "sdk", backend_kwargs: dict = None, workspace_dir=None):
        self.coding_agent = CodingAgent(backend=backend, backend_kwargs=backend_kwargs, workspace_dir=workspace_dir)

    async def calibrate(
        self,
        competition_id: str,
        meta: CompetitionMeta,
        profile: TaskProfile,
        cv_strategy,
    ) -> BaselineScore:
        """
        Generate and execute baseline pipeline.

        Args:
            competition_id: Competition ID
            meta: Competition metadata
            profile: Dataset profile
            cv_strategy: CV strategy to use

        Returns:
            BaselineScore with CV results
        """
        # 1. Generate baseline code with LLM
        baseline_code = await self._generate_code(meta, profile, cv_strategy)

        # 2. Execute via C4
        result = await self._execute_baseline(
            competition_id, baseline_code, cv_strategy
        )

        # 3. Build score object
        return BaselineScore(
            cv_score=result.cv_score,
            cv_std=result.cv_std,
            train_time=result.execution_time / cv_strategy.n_splits,
            model="baseline",
        )

    async def _generate_code(self, meta, profile, cv) -> str:
        """
        Generate baseline pipeline code using LLM.

        NO hardcoded model types or data assumptions.
        LLM chooses approach based on data characteristics.
        """
        prompt = f"""
Generate a minimal baseline pipeline for a Kaggle competition.

Dataset Profile:
- Task Type: {profile.target_type}
- Dataset Size: {profile.rows or 'unknown'} rows, {profile.features or 'unknown'} features
- Feature Types: {profile.numerical or 0} numerical, {profile.categorical or 0} categorical, {profile.text_features or 0} text, {profile.datetime_features or 0} datetime
- High Cardinality Categoricals: {profile.high_cardinality or 0}
- Missing Data Rate: {f'{profile.missing_rate:.1%}' if profile.missing_rate is not None else 'unknown'}
- Class Balance: {profile.class_balance if profile.class_balance else 'N/A'}

Competition Metric: {meta.metric} ({meta.metric_direction})
Submission Format: {meta.submission_format}

Cross-Validation Strategy (MUST USE EXACTLY):
{cv.code}

Your Task:
Generate a COMPLETE, EXECUTABLE Python baseline pipeline that:

1. **Data Loading**
   - Files are in 'data/' directory
   - Discover and load training/test files (may be CSV, parquet, images, etc.)
   - Handle file types appropriately based on extensions

2. **Choose Baseline Model**
   - Analyze the dataset characteristics above
   - Choose a simple, fast baseline model appropriate for THIS specific data:
     * Consider task type ({profile.target_type})
     * Consider dataset size ({profile.rows or 'unknown'} rows)
     * Consider feature types and sparsity
     * Consider if features are high-dimensional or low-dimensional
   - DO NOT default to any specific model - choose based on data
   - Use reasonable default hyperparameters for speed

3. **Data Preprocessing**
   - Handle missing values appropriately:
     * For numerical: consider mean/median or model's native handling
     * For categorical: consider mode or special category
     * Check if model can handle NaN natively
   - Handle categorical features appropriately:
     * For low cardinality: label encoding or one-hot
     * For high cardinality ({profile.high_cardinality}): consider target encoding, frequency encoding, or embeddings
     * Match encoding strategy to chosen model type
   - NO complex feature engineering (this is a baseline)

4. **Training & Validation**
   - Use the exact CV code provided above
   - Track CV scores across all folds
   - Calculate mean and std of CV scores
   - Track training time

5. **Test Predictions**
   - Generate predictions on test set using data/test.csv
   - Use the exact IDs from test.csv (do NOT generate new IDs)
   - Format according to: {meta.submission_format}
   - Match the format of data/sample_submission.csv exactly
   - Save to: output/submission.csv

6. **Save Results**
   - Save to: output/results.json
   - Required format: {{"status": "success", "cv_score": float, "cv_std": float, "train_time": float, "per_fold_scores": [...]}}

CRITICAL Requirements:
- Load data from 'data/' directory (files already exist - DO NOT create sample data)
- Choose model/preprocessing based on DATA CHARACTERISTICS, not hardcoded rules
- Keep it simple and fast (this is a baseline, not optimized)
- Ensure code is complete and executable
- Return ONLY the Python code, no markdown fences or explanations

Return complete Python script now:
"""

        return await call_llm(prompt)

    async def _execute_baseline(self, competition_id, code, cv_strategy):
        """Execute baseline code via C4."""
        spec = ExperimentSpec(
            experiment_id=f"{competition_id}_baseline",
            description="Baseline calibration for competition understanding",
            change_specification="Execute minimal baseline pipeline",
            current_code=code,
            competition_id=competition_id,
            cv_strategy=cv_strategy,
            retry_config=RetryConfig(max_attempts=3),
        )

        return await self.coding_agent.execute_experiment_with_retry(spec)
