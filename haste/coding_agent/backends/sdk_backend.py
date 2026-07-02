"""SDK backend — wraps claude_agent_sdk.query()."""

from typing import AsyncIterator


class SDKBackend:
    """Backend that uses the Claude Agent SDK for execution."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def execute(
        self,
        prompt: str,
        allowed_tools: list[str],
        cwd: str,
        model: str,
        max_turns: int,
        max_budget_usd: float,
    ) -> AsyncIterator[str]:
        from claude_agent_sdk import ClaudeAgentOptions, query

        options = ClaudeAgentOptions(
            allowed_tools=allowed_tools,
            cwd=cwd,
            model=model,
            max_turns=max_turns,
            max_budget_usd=max_budget_usd,
        )

        async for message in query(prompt=prompt, options=options):
            yield str(message)
