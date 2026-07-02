"""
Analyze dataset characteristics using LLM.

Responsibility: Analyze data files → structured TaskProfile
Input: Competition object from MLE-Bench
Output: TaskProfile
"""
import json

from haste.llm_client import call_llm

from .schemas import TaskProfile
from .utils import load_data_sample


class TaskProfiler:
    """Compute dataset profile using LLM analysis."""

    def __init__(self, api_key: str = None):
        pass  # No API client needed — uses CLI backend

    async def compute(self, competition) -> TaskProfile:
        """
        Analyze competition data and compute profile.

        Args:
            competition: MLE-Bench competition object

        Returns:
            TaskProfile with dataset characteristics
        """
        context = self._gather_context(competition)
        prompt = self._build_prompt(context)
        response = await self._call_llm(prompt)
        return self._parse_response(response)

    def _gather_context(self, competition) -> dict:
        """
        Gather data samples for LLM analysis.

        Discovers files dynamically instead of hardcoding filenames.
        Works across all competition types (tabular, images, text, etc.)
        """
        all_files = list(competition.public_dir.glob("*"))

        # Find training data file(s) - look for common patterns
        train_files = [
            f for f in all_files
            if any(keyword in f.name.lower() for keyword in ['train', 'training'])
            and f.is_file()
        ]

        # Find test data file(s)
        test_files = [
            f for f in all_files
            if any(keyword in f.name.lower() for keyword in ['test', 'testing'])
            and f.is_file()
        ]

        # Load samples from discovered files
        train_sample = ""
        if train_files:
            # Use first training file found
            train_sample = load_data_sample(train_files[0], nrows=100)
        else:
            train_sample = "No training data file found with standard naming (train*, training*)"

        test_sample = ""
        if test_files:
            # Use first test file found
            test_sample = load_data_sample(test_files[0], nrows=50)
        else:
            test_sample = "No test data file found with standard naming (test*, testing*)"

        return {
            'files': [f.name for f in all_files],
            'train_files': [f.name for f in train_files],
            'test_files': [f.name for f in test_files],
            'train_sample': train_sample,
            'test_sample': test_sample,
        }

    def _build_prompt(self, context: dict) -> str:
        """Build LLM prompt for profile computation."""
        return f"""
Analyze this Kaggle competition dataset and extract a TaskProfile.

All Files Available: {context['files']}
Training Files Detected: {context['train_files']}
Test Files Detected: {context['test_files']}

Training Data Sample (first 100 rows/items):
{context['train_sample']}

Test Data Sample (first 50 rows/items):
{context['test_sample']}

Analyze the data and return ONLY valid JSON:
{{
  "rows": approximate total rows in training set,
  "features": number of features (excluding target),

  "numerical": count of numeric features,
  "categorical": count of categorical features,
  "high_cardinality": count of categoricals with >50 unique values,
  "text_features": count of text columns,
  "datetime_features": count of datetime columns,

  "target_type": "binary" | "multiclass" | "regression",
  "n_classes": number of classes (null for regression),
  "class_balance": min_class_freq / max_class_freq (0-1 range),

  "missing_rate": average % missing across columns (0-1),
  "duplicate_rate": % duplicate rows (0-1),

  "rows_per_class": rows / n_classes (null for regression),
  "feature_to_row_ratio": features / rows,
  "train_test_drift": estimate if distributions differ (0.5=none, 1.0=high)
}}

Analyze the data samples carefully. Estimate where exact values unavailable.
"""

    async def _call_llm(self, prompt: str) -> str:
        """Call LLM via CLI backend (no API billing)."""
        return await call_llm(prompt)

    def _parse_response(self, response: str) -> TaskProfile:
        """Parse LLM response into Pydantic model."""
        text = response.strip()
        if not text:
            print("[task_profiler] WARNING: empty LLM response, using default profile")
            return TaskProfile()
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            data = json.loads(text[start:end])
        else:
            print("[task_profiler] WARNING: no JSON found in LLM response, using default profile")
            return TaskProfile()
        return TaskProfile(**data)
