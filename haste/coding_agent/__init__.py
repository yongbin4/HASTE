"""
Component 4: Coding Agent

Executes experiment specifications using Claude Agent SDK
and returns structured results with metrics and diagnostics.

Key responsibilities:
- Code generation and modification using Claude Agent SDK
- Autonomous execution with built-in debugging (3-strike system)
- Diagnostic monitoring for early stopping
- Metrics collection (CV scores, timing, feature importance)
- Safety checks (data leakage, resource limits)
"""

from haste.coding_agent.agent import (
    CodingAgent,
    SyncCodingAgent,
)
from haste.coding_agent.backends import (
    CLIBackend,
    SDKBackend,
    create_backend,
)
from haste.coding_agent.schemas import (
    CVStrategy,
    DiagnosticSignature,
    ExperimentResult,
    ExperimentSpec,
    ExperimentStatus,
    RetryConfig,
)

__all__ = [
    # Main agent
    "CodingAgent",
    "SyncCodingAgent",
    # Backends
    "CLIBackend",
    "SDKBackend",
    "create_backend",
    # Schemas
    "CVStrategy",
    "DiagnosticSignature",
    "ExperimentSpec",
    "ExperimentResult",
    "ExperimentStatus",
    "RetryConfig",
]
