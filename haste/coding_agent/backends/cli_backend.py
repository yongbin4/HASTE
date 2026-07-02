"""CLI backend — shells out to `claude -p` subprocess."""

import asyncio
import json
import logging
import os
from typing import AsyncIterator, Optional

from haste.usage_tracker import usage_tracker

logger = logging.getLogger(__name__)

# Retry config for rate limits
_MAX_RETRIES = 5
_INITIAL_BACKOFF_SECS = 60
_MAX_BACKOFF_SECS = 300


class CLIBackend:
    """Backend that runs the `claude` CLI in headless mode."""

    def __init__(
        self,
        claude_bin: str = "claude",
        output_format: str = "stream-json",
        permission_mode: str = "bypassPermissions",
    ):
        self.claude_bin = claude_bin
        self.output_format = output_format
        self.permission_mode = permission_mode

    async def execute(
        self,
        prompt: str,
        allowed_tools: list[str],
        cwd: str,
        model: str,
        max_turns: int,
        max_budget_usd: float,
    ) -> AsyncIterator[str]:
        cmd = [
            self.claude_bin,
            "-p",
            "--output-format", self.output_format,
            "--model", model,
            "--max-budget-usd", str(max_budget_usd),
            "--permission-mode", self.permission_mode,
        ]

        # Reasoning effort: pinned via env so it's controlled, not left to the
        # CLI's (version-dependent) default. Valid: low|medium|high|xhigh|max.
        effort = os.environ.get("HASTE_CLAUDE_EFFORT", "").strip().lower()
        if effort:
            if effort in ("low", "medium", "high", "xhigh", "max"):
                cmd.extend(["--effort", effort])
            else:
                logger.warning("Ignoring invalid HASTE_CLAUDE_EFFORT=%r", effort)

        # stream-json requires --verbose
        if self.output_format == "stream-json":
            cmd.append("--verbose")

        # Add allowed tools
        if allowed_tools:
            cmd.extend(["--allowedTools", ",".join(allowed_tools)])

        for attempt in range(_MAX_RETRIES):
            self._current_proc = None
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )

            self._current_proc = proc

            # Send prompt via stdin
            proc.stdin.write(prompt.encode())
            await proc.stdin.drain()
            proc.stdin.close()

            # Read first line to detect immediate rate-limit exit
            first_line = await proc.stdout.readline()
            if not first_line:
                # Process exited immediately — check if rate limited
                await proc.wait()
                stderr_bytes = await proc.stderr.read()
                stderr_text = stderr_bytes.decode().strip()

                # Any immediate exit (including rc=0 with no output) is likely rate limit
                is_rate_limit = (
                    "limit" in stderr_text.lower()
                    or proc.returncode == 1
                    or proc.returncode == 0  # silent rate limit: exits 0 but no output
                )
                if is_rate_limit and attempt < _MAX_RETRIES - 1:
                    wait = min(_INITIAL_BACKOFF_SECS * (2 ** attempt), _MAX_BACKOFF_SECS)
                    print(
                        f"[C4-CLI] No output / rate limited (rc={proc.returncode}, "
                        f"attempt {attempt + 1}/{_MAX_RETRIES}), waiting {wait}s..."
                    )
                    await asyncio.sleep(wait)
                    continue
                if proc.returncode not in (0, None):
                    raise RuntimeError(
                        f"claude CLI exited with code {proc.returncode}: {stderr_text}"
                    )
                # Exhausted retries with rc=0 empty output
                return

            # Got output — process normally (not rate limited)
            decoded = first_line.decode().strip()
            if decoded:
                message = self._parse_line(decoded)
                if message is not None:
                    yield message

            # Continue reading remaining output
            while True:
                line = await proc.stdout.readline()

                if not line:  # EOF
                    break

                decoded = line.decode().strip()
                if not decoded:
                    continue

                message = self._parse_line(decoded)
                if message is not None:
                    yield message

            await proc.wait()

            if proc.returncode not in (0, None, -9, -15):
                stderr_bytes = await proc.stderr.read()
                stderr_text = stderr_bytes.decode().strip()
                # Check if rate limit hit mid-execution
                is_rate_limit = "limit" in stderr_text.lower()
                if is_rate_limit and attempt < _MAX_RETRIES - 1:
                    wait = min(_INITIAL_BACKOFF_SECS * (2 ** attempt), _MAX_BACKOFF_SECS)
                    print(
                        f"[C4-CLI] Rate limited mid-execution (attempt {attempt + 1}/{_MAX_RETRIES}), "
                        f"waiting {wait}s before retry..."
                    )
                    await asyncio.sleep(wait)
                    continue
                raise RuntimeError(
                    f"claude CLI exited with code {proc.returncode}: {stderr_text}"
                )

            # Success — exit retry loop
            return

        raise RuntimeError(f"claude CLI rate limited after {_MAX_RETRIES} retries")

    def _parse_line(self, line: str) -> Optional[str]:
        """Parse a single line of CLI output into a message string."""
        if self.output_format == "text":
            return line

        # stream-json or json
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            # Not valid JSON — return raw line
            return line

        # stream-json emits objects with a "type" field
        msg_type = data.get("type", "")

        if msg_type == "assistant":
            # Extract text content from assistant messages
            content = data.get("message", {}).get("content", [])
            parts = []
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    parts.append(block["text"])
            return " ".join(parts) if parts else None

        if msg_type == "result":
            # Final result message — also extract usage data
            usage = data.get("usage", {})
            cost = data.get("total_cost_usd", 0.0)
            if usage:
                usage_tracker.record(
                    input_tokens=usage.get("input_tokens", 0),
                    output_tokens=usage.get("output_tokens", 0),
                    cost_usd=cost,
                    source="c4_cli",
                )

            result_text = data.get("result", "")
            if result_text:
                return result_text
            # Also check subtype for tool results
            return data.get("text", None)

        # For other types, return a short summary if there's useful info
        if msg_type in ("tool_use", "tool_result"):
            tool_name = data.get("tool_name", data.get("name", ""))
            if tool_name:
                return f"[Tool: {tool_name}]"

        return None
