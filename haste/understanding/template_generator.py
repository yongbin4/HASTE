"""
Generate script template and data subsample for prototyping.

Responsibility: Generate template code with placeholders → create 25% stratified
subsample + fold indices → return TemplateOutput (NO model execution in C1)

Input: CompetitionMeta, TaskProfile, CVStrategy
Output: TemplateOutput
"""

from pathlib import Path

from haste.llm_client import call_llm

from .schemas import CompetitionMeta, TaskProfile, TemplateOutput

# Placeholder markers the LLM inserts into the script template
PLACEHOLDER_MARKERS = [
    "MODEL_PLACEHOLDER",
    "ENCODING_PLACEHOLDER",
    "FEATURES_PLACEHOLDER",
    "PREPROCESSING_PLACEHOLDER",
    "TUNING_PLACEHOLDER",
]


class TemplateGenerator:
    """Generate script template with placeholders and create data subsample."""

    def __init__(self, workspace_dir: Path = None):
        self.workspace_dir = workspace_dir or Path.cwd()

    async def generate_template(
        self,
        competition_id: str,
        meta: CompetitionMeta,
        profile: TaskProfile,
        cv_strategy,
    ) -> TemplateOutput:
        """
        Generate script template + data subsample for prototyping.

        No model is executed. The template contains placeholder markers
        that the Prototyper will fill with different options.

        Args:
            competition_id: Competition ID
            meta: Competition metadata
            profile: Dataset profile
            cv_strategy: CV strategy for full-fidelity runs

        Returns:
            TemplateOutput with template script, subsample path, fold indices path
        """
        # 1. Generate template code with placeholders via LLM
        template_code = await self._generate_template_code(meta, profile, cv_strategy)

        # 2. Create data subsample + fold indices (deterministic, no LLM)
        prototype_dir = self.workspace_dir / competition_id / "prototype_data"
        prototype_dir.mkdir(parents=True, exist_ok=True)

        subsample_path, fold_indices_path = self._create_subsample_artifacts(
            competition_id, profile, prototype_dir
        )

        # 3. Find which placeholders are actually in the template
        found_markers = [m for m in PLACEHOLDER_MARKERS if f"# {m}" in template_code]

        return TemplateOutput(
            script_template=template_code,
            subsample_path=str(subsample_path),
            fold_indices_path=str(fold_indices_path),
            placeholder_markers=found_markers,
        )

    async def _generate_template_code(self, meta, profile, cv) -> str:
        """
        Generate a pipeline template with placeholder markers via LLM.

        The template is a complete Python script, except that the model definition,
        encoding, feature engineering, preprocessing, and tuning sections contain
        placeholder comments (e.g., # MODEL_PLACEHOLDER) instead of actual code.
        """
        prompt = f"""
Generate a TEMPLATE pipeline for a Kaggle competition. This template will be used
for prototyping — different model/encoding/feature options will be tested by
replacing the placeholder sections.

Dataset Profile:
- Task Type: {profile.target_type}
- Dataset Size: {profile.rows or 'unknown'} rows, {profile.features or 'unknown'} features
- Feature Types: {profile.numerical or 0} numerical, {profile.categorical or 0} categorical, {profile.text_features or 0} text, {profile.datetime_features or 0} datetime
- High Cardinality Categoricals: {profile.high_cardinality or 0}
- Missing Data Rate: {f'{profile.missing_rate:.1%}' if profile.missing_rate is not None else 'unknown'}
- Class Balance: {profile.class_balance if profile.class_balance else 'N/A'}

Competition Metric: {meta.metric} ({meta.metric_direction})
Submission Format: {meta.submission_format}

Cross-Validation Strategy (MUST USE EXACTLY for full-fidelity runs):
{cv.code}

Your Task:
Generate a COMPLETE Python pipeline template with the following PLACEHOLDER SECTIONS.
Each placeholder is a comment line that marks where different options will be swapped in.

The template MUST contain these 5 placeholder sections, each clearly marked:

1. **# MODEL_PLACEHOLDER** — Where the model is defined and instantiated.
   Put a simple default model here (e.g., LightGBM with defaults) that makes
   the template runnable as-is, but clearly mark it as a placeholder section
   with START and END comments:
   ```
   # === MODEL_PLACEHOLDER START ===
   model = lgb.LGBMClassifier()  # Default — will be replaced during prototyping
   # === MODEL_PLACEHOLDER END ===
   ```

2. **# ENCODING_PLACEHOLDER** — Where categorical encoding happens.
   Same pattern: working default + START/END markers.

3. **# FEATURES_PLACEHOLDER** — Where feature engineering happens.
   Same pattern. Default: no feature engineering (pass-through).

4. **# PREPROCESSING_PLACEHOLDER** — Where missing value handling and
   data cleaning happens. Same pattern.

5. **# TUNING_PLACEHOLDER** — Where hyperparameters are set/overridden.
   Same pattern. Default: no tuning (use model defaults).

The rest of the pipeline MUST be complete and working:

1. **Data Loading**
   - Load from 'data/' directory
   - Handle file types appropriately
   - Support both subsample mode (load from prototype_data/) and full mode

2. **Data Subsample Support**
   - Check for environment variable PROTOTYPE_MODE=1
   - If set: load data from 'prototype_data/subsample.csv' and fold indices
     from 'prototype_data/fold_indices.json' instead of full data + CV
   - If not set: use full data with the CV strategy above

3. **Training & Validation**
   - Proper CV loop (or single fold in prototype mode)
   - Track scores, timing
   - Save OOF predictions to output/oof_predictions.csv

4. **Test Predictions**
   - Use exact IDs from test data
   - Format: {meta.submission_format}
   - Match sample_submission.csv format exactly
   - Save to: output/submission.csv

5. **Save Results**
   - Save to: output/results.json
   - Format: {{"status": "success", "cv_score": float, "cv_std": float, "execution_time": float}}

CRITICAL Requirements:
- The template MUST be runnable as-is with the default placeholders
- Each placeholder section MUST have START and END markers
- Load data from 'data/' directory (files already exist)
- Keep non-placeholder code clean and general
- Return ONLY the Python code, no markdown fences or explanations

Return complete Python script template now:
"""
        return await call_llm(prompt)

    def _create_subsample_artifacts(
        self,
        competition_id: str,
        profile: TaskProfile,
        prototype_dir: Path,
    ) -> tuple[Path, Path]:
        """
        Create deterministic data subsample and fold indices for prototyping.

        Generates a Python script that:
        1. Loads full training data
        2. Creates 25% stratified subsample
        3. Saves subsample to prototype_data/subsample.csv
        4. Creates one fold split (train/val indices) and saves to fold_indices.json

        Returns paths to the subsample script that will be executed separately.
        The subsample script is saved and executed by the Prototyper before
        running any prototypes, since it needs the actual data files.
        """
        subsample_script_path = prototype_dir / "create_subsample.py"
        subsample_path = prototype_dir / "subsample.csv"
        fold_indices_path = prototype_dir / "fold_indices.json"

        # Determine stratification based on task type
        stratify_code = ""
        if profile.target_type in ("binary", "multiclass"):
            stratify_code = ", stratify=df[target_col]"

        subsample_script = f'''"""Auto-generated: create 25% stratified subsample + fold indices for prototyping."""
import json
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split

# Find training data
data_dir = Path("data")
train_files = list(data_dir.glob("train*"))
if not train_files:
    train_files = list(data_dir.glob("*train*"))

# Load training data
train_file = train_files[0]
if train_file.suffix == ".csv":
    df = pd.read_csv(train_file)
elif train_file.suffix == ".parquet":
    df = pd.read_parquet(train_file)
else:
    df = pd.read_csv(train_file)

# Identify target column (last column or common names)
target_candidates = ["target", "label", "class", "y", "Target", "Label"]
target_col = None
for col in target_candidates:
    if col in df.columns:
        target_col = col
        break
if target_col is None:
    target_col = df.columns[-1]  # Default to last column

print(f"Using target column: {{target_col}}")
print(f"Full dataset: {{len(df)}} rows")

# Create 25% stratified subsample
subsample, _ = train_test_split(
    df, train_size=0.25, random_state=42{stratify_code}
)
subsample = subsample.reset_index(drop=True)
print(f"Subsample: {{len(subsample)}} rows (25%)")

# Save subsample
output_dir = Path("prototype_data")
output_dir.mkdir(exist_ok=True)
subsample.to_csv(output_dir / "subsample.csv", index=False)

# Create one fold split (75% train, 25% val within subsample)
n = len(subsample)
indices = np.arange(n)
np.random.seed(42)
np.random.shuffle(indices)
split_point = int(n * 0.75)
fold_indices = {{
    "train_indices": indices[:split_point].tolist(),
    "val_indices": indices[split_point:].tolist(),
}}
with open(output_dir / "fold_indices.json", "w") as f:
    json.dump(fold_indices, f)

print(f"Fold split: {{split_point}} train, {{n - split_point}} val")
print("Subsample and fold indices saved to prototype_data/")
'''

        subsample_script_path.write_text(subsample_script)

        return subsample_path, fold_indices_path
