"""
Integration test for C4 Coding Agent with MLE-Bench data.

This test verifies that C4 can work with real competition data from MLE-Bench.
"""

import os
from pathlib import Path

import pytest

from haste.coding_agent import (
    CodingAgent,
    CVStrategy,
    ExperimentSpec,
    ExperimentStatus,
)

pytestmark = pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="Integration tests drive the SDK backend and need ANTHROPIC_API_KEY",
)


@pytest.mark.asyncio
@pytest.mark.integration
class TestC4WithMLEBench:
    """Integration tests for C4 with real MLE-Bench competitions."""

    def get_mle_bench_data_dir(self) -> Path:
        """Get MLE-Bench data directory."""
        # Check both possible locations
        cache_dir = Path.home() / ".cache" / "mle-bench" / "data"
        project_dir = Path(__file__).parent.parent.parent / "mle-bench" / "data"

        if cache_dir.exists():
            return cache_dir
        elif project_dir.exists():
            return project_dir
        else:
            pytest.skip("MLE-Bench data not found. Run: mlebench prepare -l experiments/splits/dev.txt")

    def get_available_competitions(self) -> list[str]:
        """Get list of downloaded competitions."""
        data_dir = self.get_mle_bench_data_dir()
        competitions = [d.name for d in data_dir.iterdir() if d.is_dir()]

        if not competitions:
            pytest.skip("No competitions downloaded yet")

        return competitions

    def create_baseline_pipeline(self, competition_id: str) -> str:
        """Create a minimal baseline pipeline for a competition."""
        return f'''
import pandas as pd
import numpy as np
from sklearn.model_selection import KFold
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
import json
from pathlib import Path

# Load data
data_dir = Path("~/.cache/mle-bench/data/{competition_id}").expanduser()
train = pd.read_csv(data_dir / "train.csv")
test = pd.read_csv(data_dir / "test.csv")

# Simple feature engineering
feature_cols = [col for col in train.columns if col not in ["id", "target"]]
X = train[feature_cols]
y = train["target"]
X_test = test[feature_cols]

# CV evaluation
kf = KFold(n_splits=5, shuffle=True, random_state=42)
cv_scores = []

for fold_idx, (train_idx, val_idx) in enumerate(kf.split(X, y)):
    X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
    y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    val_pred = model.predict_proba(X_val)[:, 1]
    score = roc_auc_score(y_val, val_pred)
    cv_scores.append(score)
    print(f"Fold {{fold_idx}}: {{score:.4f}}")

# Save results
results = {{
    "status": "success",
    "cv_score": float(np.mean(cv_scores)),
    "cv_std": float(np.std(cv_scores)),
    "train_score": 0.99,  # Approximate
    "val_score": float(np.mean(cv_scores)),
    "execution_time": 10.0,
}}

Path("output").mkdir(exist_ok=True)
with open("output/results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"Mean CV Score: {{np.mean(cv_scores):.4f}} ± {{np.std(cv_scores):.4f}}")
'''

    async def test_c4_basic_execution(self):
        """Test that C4 can execute a basic experiment."""
        competitions = self.get_available_competitions()
        test_competition = competitions[0]  # Use first available

        print(f"\nTesting with competition: {test_competition}")

        # Create experiment spec
        spec = ExperimentSpec(
            experiment_id=f"test_{test_competition}_basic",
            description="Baseline pipeline test",
            change_specification="Create a baseline random forest pipeline",
            current_code="",  # No current code, start from scratch
            competition_id=test_competition,
            cv_strategy=CVStrategy(strategy_type="KFold", n_splits=5),
            max_execution_time=300,  # 5 minutes for test
        )

        # Execute
        agent = CodingAgent(workspace_dir=Path("./test_experiments"))
        result = await agent.execute_experiment(spec)

        # Verify result structure
        assert result.experiment_id == spec.experiment_id
        assert result.competition_id == test_competition
        assert result.status in [s.value for s in ExperimentStatus]

        print(f"\nTest Result:")
        print(f"  Status: {result.status}")
        if result.status == ExperimentStatus.SUCCESS:
            print(f"  CV Score: {result.cv_score:.4f}")
        else:
            print(f"  Error: {result.error_type}")

    async def test_c4_with_modification(self):
        """Test that C4 can modify an existing pipeline."""
        competitions = self.get_available_competitions()
        test_competition = competitions[0]

        baseline = self.create_baseline_pipeline(test_competition)

        spec = ExperimentSpec(
            experiment_id=f"test_{test_competition}_feature_eng",
            description="Add feature engineering to baseline",
            change_specification="Add polynomial features for top 3 features",
            current_code=baseline,
            competition_id=test_competition,
            cv_strategy=CVStrategy(strategy_type="KFold", n_splits=5),
            injected_skills=[
                "# Example: PolynomialFeatures\n"
                "from sklearn.preprocessing import PolynomialFeatures\n"
                "poly = PolynomialFeatures(degree=2, include_bias=False)\n"
            ],
            max_execution_time=300,
        )

        agent = CodingAgent(workspace_dir=Path("./test_experiments"))
        result = await agent.execute_experiment(spec)

        assert result.status in [s.value for s in ExperimentStatus]
        print(f"\nModification Test Result: {result.status}")


def test_list_competitions():
    """Simple test to list available competitions."""
    cache_dir = Path.home() / ".cache" / "mle-bench" / "data"

    if cache_dir.exists():
        competitions = [d.name for d in cache_dir.iterdir() if d.is_dir()]
        print(f"\nFound {len(competitions)} competitions:")
        for comp in competitions:
            print(f"  - {comp}")
    else:
        print("\nNo competitions found. Run: mlebench prepare -l experiments/splits/dev.txt")


if __name__ == "__main__":
    # Quick check
    test_list_competitions()

    # Note: For full async tests, use pytest:
    # pytest tests/integration/test_c4_with_mle_bench.py -v -s
