"""Backend implementations for C4 Coding Agent."""

from typing import Literal, Optional

from haste.coding_agent.backends.base import AgentBackend
from haste.coding_agent.backends.cli_backend import CLIBackend
from haste.coding_agent.backends.sdk_backend import SDKBackend

BackendType = Literal["sdk", "cli"]


def create_backend(
    backend_type: BackendType = "sdk",
    **kwargs,
) -> AgentBackend:
    """
    Factory function to create an agent backend.

    Args:
        backend_type: "sdk" for Claude Agent SDK, "cli" for claude CLI subprocess
        **kwargs: Backend-specific arguments
            SDK: api_key (str)
            CLI: claude_bin (str), output_format (str), permission_mode (str)

    Returns:
        An AgentBackend instance
    """
    if backend_type == "sdk":
        return SDKBackend(**kwargs)
    elif backend_type == "cli":
        return CLIBackend(**kwargs)
    else:
        raise ValueError(f"Unknown backend type: {backend_type!r}. Use 'sdk' or 'cli'.")


__all__ = [
    "AgentBackend",
    "BackendType",
    "CLIBackend",
    "SDKBackend",
    "create_backend",
]
