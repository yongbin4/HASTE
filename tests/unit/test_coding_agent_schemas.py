"""
Unit tests for C4 Coding Agent schemas.

Tests the Pydantic models for ExperimentSpec and ExperimentResult.
"""

import pytest

from haste.coding_agent.schemas import (
    CVStrategy,
    DiagnosticSignature,
    ExperimentResult,
    ExperimentSpec,
    ExperimentStatus,
)


class TestCVStrategy:
    """Test CVStrategy model."""

    def test_default_values(self):
        """Test default values are set correctly."""
        cv = CVStrategy(strategy_type="KFold")
        assert cv.n_splits == 5
        assert cv.shuffle is True
        assert cv.random_state == 42

    def test_custom_values(self):
        """Test custom values can be set."""
        cv = CVStrategy(
            strategy_type="StratifiedKFold",
            n_splits=10,
            shuffle=False,
            random_state=123,
        )
        assert cv.strategy_type == "StratifiedKFold"
        assert cv.n_splits == 10
        assert cv.shuffle is False
        assert cv.random_state == 123


class TestDiagnosticSignature:
    """Test DiagnosticSignature model."""

    def test_minimal_signature(self):
        """Test creating signature with required fields only."""
        sig = DiagnosticSignature(
            condition="train_val_gap > 0.03",
            alert_name="overfitting_detected",
        )
        assert sig.condition == "train_val_gap > 0.03"
        assert sig.alert_name == "overfitting_detected"
        assert sig.description is None

    def test_full_signature(self):
        """Test creating signature with all fields."""
        sig = DiagnosticSignature(
            condition="memory_usage > 0.9",
            alert_name="memory_warning",
            description="Memory usage exceeds 90%",
        )
        assert sig.description == "Memory usage exceeds 90%"


class TestExperimentSpec:
    """Test ExperimentSpec model."""

    def test_minimal_spec(self):
        """Test creating spec with required fields only."""
        spec = ExperimentSpec(
            experiment_id="exp_001",
            description="Test experiment",
            change_specification="Add feature X",
            current_code="print('hello')",
            competition_id="test-competition",
            cv_strategy=CVStrategy(strategy_type="KFold"),
        )
        assert spec.experiment_id == "exp_001"
        assert spec.injected_skills == []
        assert spec.failure_warnings == []
        assert spec.diagnostic_signatures == []
        assert spec.attempt_number == 1
        assert spec.max_execution_time == 14400  # 4 hours default

    def test_full_spec(self):
        """Test creating spec with all fields."""
        spec = ExperimentSpec(
            experiment_id="exp_002",
            description="Complex experiment",
            change_specification="Add polynomial features",
            current_code="# code here",
            competition_id="spaceship-titanic",
            cv_strategy=CVStrategy(strategy_type="KFold"),
            injected_skills=["skill1", "skill2"],
            failure_warnings=["warning1"],
            diagnostic_signatures=[
                DiagnosticSignature(
                    condition="x > 0",
                    alert_name="alert1",
                )
            ],
            previous_attempt_feedback="Previous failed",
            attempt_number=2,
            max_execution_time=1800,
            expected_improvement=0.05,
        )
        assert len(spec.injected_skills) == 2
        assert len(spec.failure_warnings) == 1
        assert len(spec.diagnostic_signatures) == 1
        assert spec.attempt_number == 2
        assert spec.expected_improvement == 0.05

    def test_serialization(self):
        """Test spec can be serialized to JSON."""
        spec = ExperimentSpec(
            experiment_id="exp_003",
            description="Test",
            change_specification="Change X",
            current_code="code",
            competition_id="comp",
            cv_strategy=CVStrategy(strategy_type="KFold"),
        )
        json_data = spec.model_dump_json()
        assert "exp_003" in json_data
        assert "KFold" in json_data


class TestExperimentResult:
    """Test ExperimentResult model."""

    def test_success_result(self):
        """Test creating a successful result."""
        result = ExperimentResult(
            experiment_id="exp_001",
            competition_id="test-comp",
            status=ExperimentStatus.SUCCESS,
            cv_score=0.85,
            cv_std=0.02,
            train_score=0.92,
            val_score=0.85,
        )
        assert result.status == ExperimentStatus.SUCCESS
        assert result.cv_score == 0.85
        # train_val_gap should be auto-calculated
        assert result.train_val_gap == pytest.approx(0.07)

    def test_error_result(self):
        """Test creating an error result."""
        result = ExperimentResult(
            experiment_id="exp_002",
            competition_id="test-comp",
            status=ExperimentStatus.ERROR,
            error_trace="ValueError: something went wrong",
            error_type="ValueError",
        )
        assert result.status == ExperimentStatus.ERROR
        assert result.error_type == "ValueError"
        assert "something went wrong" in result.error_trace
        assert result.cv_score is None

    def test_diagnostic_alerts(self):
        """Test result with diagnostic alerts."""
        result = ExperimentResult(
            experiment_id="exp_003",
            competition_id="test-comp",
            status=ExperimentStatus.ABORTED,
            diagnostic_alerts=["overfitting_detected", "memory_warning"],
            early_stopped=True,
            cv_folds_completed=3,
        )
        assert len(result.diagnostic_alerts) == 2
        assert result.early_stopped is True
        assert result.cv_folds_completed == 3

    def test_serialization(self):
        """Test result can be serialized to JSON."""
        result = ExperimentResult(
            experiment_id="exp_004",
            competition_id="comp",
            status=ExperimentStatus.SUCCESS,
            cv_score=0.90,
        )
        json_data = result.model_dump_json()
        assert "exp_004" in json_data
        assert "success" in json_data
        assert "0.9" in json_data


class TestExperimentStatus:
    """Test ExperimentStatus enum."""

    def test_all_statuses(self):
        """Test all status values are defined."""
        assert ExperimentStatus.SUCCESS == "success"
        assert ExperimentStatus.FAILED == "failed"
        assert ExperimentStatus.ERROR == "error"
        assert ExperimentStatus.ABORTED == "aborted"

    def test_status_in_result(self):
        """Test status can be used in ExperimentResult."""
        for status in [
            ExperimentStatus.SUCCESS,
            ExperimentStatus.FAILED,
            ExperimentStatus.ERROR,
            ExperimentStatus.ABORTED,
        ]:
            result = ExperimentResult(
                experiment_id="test",
                competition_id="comp",
                status=status,
            )
            assert result.status == status
