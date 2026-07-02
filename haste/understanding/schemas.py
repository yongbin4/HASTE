"""
Pydantic schemas for C1 component.
Clean data contracts between modules.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field, validator

from haste.coding_agent import CVStrategy


class CompetitionMeta(BaseModel):
    """
    Competition metadata extracted from description.

    Produced by: MetaParser
    Used by: TemplateGenerator, Prototyper
    """
    competition_id: str
    metric: str  # "accuracy", "auc", "rmse"
    metric_direction: Literal["maximize", "minimize"]
    submission_format: str  # Expected CSV columns
    special_rules: list[str] = Field(default_factory=list)

    class Config:
        frozen = True  # Immutable


class TaskProfile(BaseModel):
    """
    Dataset characteristics computed from training data.

    Produced by: TaskProfiler
    Used by: CVSelector, TemplateGenerator, Prototyper
    """
    # Data shape (None for non-tabular modalities like vision/audio)
    rows: Optional[int] = None
    features: Optional[int] = None

    # Feature types
    numerical: Optional[int] = None
    categorical: Optional[int] = None
    high_cardinality: Optional[int] = 0
    text_features: Optional[int] = 0
    datetime_features: Optional[int] = 0

    @validator("high_cardinality", "text_features", "datetime_features", pre=True, always=True)
    def coerce_none_to_zero(cls, v):
        return v if v is not None else 0

    # Target characteristics
    target_type: Optional[Literal["binary", "multiclass", "multilabel", "regression"]] = None
    n_classes: Optional[int] = None
    class_balance: Optional[float] = None

    # Data quality
    missing_rate: Optional[float] = None
    duplicate_rate: Optional[float] = None

    # Derived metrics
    rows_per_class: Optional[float] = None
    feature_to_row_ratio: Optional[float] = None
    train_test_drift: Optional[float] = None

    class Config:
        frozen = True


class BaselineScore(BaseModel):
    """
    Results from baseline calibration (legacy, kept for backward compat).

    In the new flow, baseline score comes from the lowest CP1 prototype.
    """
    cv_score: float
    cv_std: float
    lb_score: Optional[float] = None
    cv_lb_gap: Optional[float] = None
    train_time: float  # Seconds per fold
    memory_peak: Optional[float] = None
    model: str


class TemplateOutput(BaseModel):
    """
    Output from template generation phase.

    The script template contains placeholder markers (e.g., # MODEL_PLACEHOLDER)
    that the Prototyper fills with different options. The subsample and fold
    indices are used for cheap prototype runs (25% data, 1 fold).
    """
    script_template: str  # Complete Python script with placeholder markers
    subsample_path: str  # Path to 25% stratified data subsample
    fold_indices_path: str  # Path to JSON with one fold's train/val indices
    placeholder_markers: list[str] = Field(default_factory=list)  # Markers found in template


class C1Output(BaseModel):
    """
    Complete output from Component 1.

    Interface to Prototyper and DomainAgent.
    """
    competition_meta: CompetitionMeta
    task_profile: TaskProfile
    cv_strategy: CVStrategy  # From C4 schemas — used for full-fidelity runs
    template_output: TemplateOutput  # Script template + subsample for prototyping
