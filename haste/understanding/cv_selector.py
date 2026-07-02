"""
Select cross-validation strategy based on data characteristics.

Responsibility: TaskProfile → CVStrategy
Input: TaskProfile
Output: CVStrategy (from C4 schemas)
"""
from haste.coding_agent import CVStrategy

from .schemas import TaskProfile


class CVSelector:
    """Select appropriate CV strategy using decision rules."""

    def select(self, profile: TaskProfile) -> CVStrategy:
        """
        Choose CV strategy based on dataset characteristics.

        Decision logic from design doc:
        - Temporal data → TimeSeriesSplit (detect via datetime features)
        - Imbalanced binary/multiclass → StratifiedKFold
        - Very small data (<5K rows) → increase n_splits
        - Default → StratifiedKFold 5-fold

        Args:
            profile: Dataset profile

        Returns:
            CVStrategy with exact sklearn code
        """
        # Check for temporal data first (highest priority)
        if self._is_temporal(profile):
            strategy = "TimeSeriesSplit"
            n_splits = 5
            shuffle = False  # Never shuffle time series

        # Check for imbalanced classes
        elif self._is_imbalanced(profile):
            strategy = "StratifiedKFold"
            n_splits = 10 if (profile.rows is not None and profile.rows < 5000) else 5
            shuffle = True

        # Small dataset (increase splits for better validation)
        elif profile.rows is not None and profile.rows < 5000:
            strategy = "StratifiedKFold" if profile.target_type != "regression" else "KFold"
            n_splits = 10
            shuffle = True

        # Default cases
        else:
            strategy = "StratifiedKFold" if profile.target_type != "regression" else "KFold"
            n_splits = 5
            shuffle = True

        # Generate exact sklearn code
        code = self._generate_code(strategy, n_splits, shuffle)

        return CVStrategy(
            strategy_type=strategy,
            n_splits=n_splits,
            shuffle=shuffle,
            random_state=42 if shuffle else None,
            code=code,
        )

    def _is_temporal(self, profile: TaskProfile) -> bool:
        """
        Detect if data has temporal/time-series structure.

        Indicators:
        - Has datetime features
        - TODO: Could also check column names via LLM for temporal indicators
        """
        # Check for datetime features
        if profile.datetime_features is not None and profile.datetime_features > 0:
            return True

        # Could add more sophisticated detection here
        # (e.g., check if competition description mentions time series)

        return False

    def _is_imbalanced(self, profile: TaskProfile) -> bool:
        """Check if dataset is imbalanced."""
        if profile.class_balance is None:
            return False
        return profile.class_balance < 0.2

    def _generate_code(self, strategy: str, n_splits: int, shuffle: bool) -> str:
        """Generate exact sklearn CV code."""
        if strategy == "StratifiedKFold":
            return f"cv = StratifiedKFold(n_splits={n_splits}, shuffle={shuffle}, random_state=42)"
        elif strategy == "KFold":
            return f"cv = KFold(n_splits={n_splits}, shuffle={shuffle}, random_state=42)"
        elif strategy == "TimeSeriesSplit":
            return f"cv = TimeSeriesSplit(n_splits={n_splits})"
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
