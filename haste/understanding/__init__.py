"""
Component 1: Competition Understanding

Public API for analyzing competitions and generating templates.
"""
from .pipeline import CompetitionUnderstanding
from .schemas import (
    BaselineScore,
    C1Output,
    CompetitionMeta,
    TaskProfile,
    TemplateOutput,
)
from .template_generator import TemplateGenerator

__all__ = [
    "CompetitionUnderstanding",
    "CompetitionMeta",
    "TaskProfile",
    "BaselineScore",
    "TemplateOutput",
    "TemplateGenerator",
    "C1Output",
]
