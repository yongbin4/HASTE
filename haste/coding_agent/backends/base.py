"""Backend protocol for C4 Coding Agent execution."""

from typing import AsyncIterator, Protocol, runtime_checkable


@runtime_checkable
class AgentBackend(Protocol):
    """Protocol for agent execution backends."""

    async def execute(
        self,
        prompt: str,
        allowed_tools: list[str],
        cwd: str,
        model: str,
        max_turns: int,
        max_budget_usd: float,
    ) -> AsyncIterator[str]:
        """
        Execute an agent task and yield message strings.

        Args:
            prompt: The task prompt for the agent
            allowed_tools: List of tool names the agent can use
            cwd: Working directory for the agent
            model: Model identifier
            max_turns: Maximum conversation turns (may be ignored by some backends)
            max_budget_usd: Maximum budget in USD

        Yields:
            Message strings from the agent execution
        """
        ...
