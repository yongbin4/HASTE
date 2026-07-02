"""
LLM Client: routes all LLM calls through the Claude CLI backend.

This eliminates direct Anthropic API calls, so all usage goes through
the Claude Code subscription (no API billing).

Usage:
    text = await call_llm(prompt)
    text = await call_llm(prompt, max_tokens=4096)
"""

import asyncio
import json
import os

from haste.config import config
from haste.usage_tracker import usage_tracker

# Retry config for rate limits
MAX_RETRIES = 5
INITIAL_BACKOFF_SECS = 60  # Start at 60s, double each retry, cap at 300s
MAX_BACKOFF_SECS = 300


async def call_llm(
    prompt: str,
    claude_bin: str = None,
    max_tokens: int = 2048,
) -> str:
    """
    Send a prompt to the Claude CLI and return the text response.

    Uses `claude -p` with JSON output format to capture both the response
    text and token usage metrics. No API billing — all usage goes through
    the Claude Code subscription.

    Retries with exponential backoff on rate limit errors (CLI exit code 1).

    Args:
        prompt: The prompt to send
        claude_bin: Path to claude binary (default: from config)
        max_tokens: Maximum response tokens

    Returns:
        Text response from the LLM
    """
    bin_path = claude_bin or config.C4_CLAUDE_BIN

    cmd = [
        bin_path,
        "-p",
        "--output-format", "json",
    ]

    # Pin reasoning effort via env (controlled, not CLI-default). low|medium|high|xhigh|max.
    effort = os.environ.get("HASTE_CLAUDE_EFFORT", "").strip().lower()
    if effort in ("low", "medium", "high", "xhigh", "max"):
        cmd.extend(["--effort", effort])

    # Pin model via env (controlled). Unset -> CLI default, so existing Sonnet runs
    # are unchanged. Set e.g. HASTE_CLAUDE_MODEL=claude-opus-4-8 for a full-Opus run.
    model = os.environ.get("HASTE_CLAUDE_MODEL", "").strip()
    if model:
        cmd.extend(["--model", model])

    for attempt in range(MAX_RETRIES):
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await proc.communicate(prompt.encode())

        if proc.returncode == 0:
            raw = stdout.decode().strip()

            # Empty response = silent rate limit (CLI exits 0 but produces nothing)
            if not raw:
                if attempt < MAX_RETRIES - 1:
                    wait = min(INITIAL_BACKOFF_SECS * (2 ** attempt), MAX_BACKOFF_SECS)
                    print(
                        f"[llm_client] Empty response (silent rate limit, attempt "
                        f"{attempt + 1}/{MAX_RETRIES}), waiting {wait}s..."
                    )
                    await asyncio.sleep(wait)
                    continue
                raise RuntimeError("Claude CLI returned empty response after all retries")

            # Try to parse as JSON to extract usage info
            try:
                data = json.loads(raw)
                result_text = data.get("result", raw)

                # Check for empty result inside valid JSON (another rate limit pattern)
                if not result_text and attempt < MAX_RETRIES - 1:
                    wait = min(INITIAL_BACKOFF_SECS * (2 ** attempt), MAX_BACKOFF_SECS)
                    print(
                        f"[llm_client] Empty result in JSON (attempt "
                        f"{attempt + 1}/{MAX_RETRIES}), waiting {wait}s..."
                    )
                    await asyncio.sleep(wait)
                    continue

                # Extract and record usage
                usage = data.get("usage", {})
                cost = data.get("total_cost_usd", 0.0)
                usage_tracker.record(
                    input_tokens=usage.get("input_tokens", 0),
                    output_tokens=usage.get("output_tokens", 0),
                    cost_usd=cost,
                    source="llm_client",
                )

                return result_text
            except (json.JSONDecodeError, TypeError):
                # Non-JSON output — could be a rate limit message in plain text
                if "limit" in raw.lower() and attempt < MAX_RETRIES - 1:
                    wait = min(INITIAL_BACKOFF_SECS * (2 ** attempt), MAX_BACKOFF_SECS)
                    print(
                        f"[llm_client] Rate limit in response text (attempt "
                        f"{attempt + 1}/{MAX_RETRIES}), waiting {wait}s..."
                    )
                    await asyncio.sleep(wait)
                    continue
                # Genuine non-JSON response — return as-is
                return raw

        # Non-zero exit code — check if rate limit
        error_msg = stderr.decode().strip()
        stdout_msg = stdout.decode().strip()

        is_rate_limit = (
            "limit" in error_msg.lower()
            or "limit" in stdout_msg.lower()
            or "too many" in error_msg.lower()
            or proc.returncode == 1
        )

        if is_rate_limit and attempt < MAX_RETRIES - 1:
            wait = min(INITIAL_BACKOFF_SECS * (2 ** attempt), MAX_BACKOFF_SECS)
            print(
                f"[llm_client] Rate limited (exit {proc.returncode}, attempt "
                f"{attempt + 1}/{MAX_RETRIES}), waiting {wait}s..."
            )
            await asyncio.sleep(wait)
            continue

        # Non-rate-limit error or final attempt — raise
        raise RuntimeError(f"Claude CLI error (exit {proc.returncode}): {error_msg}")

    raise RuntimeError(f"Claude CLI rate limited after {MAX_RETRIES} retries")
