"""
Usage Tracker: accumulate token usage and cost across the full run.

Thread-safe singleton that any module can import and record usage to.
Supports per-phase breakdown (c1, prototyping, refinement, learnings).

Usage:
    from haste.usage_tracker import usage_tracker
    usage_tracker.record(input_tokens=100, output_tokens=50, cost_usd=0.01, source="llm_client")
    totals = usage_tracker.get_totals()
"""

import threading
from dataclasses import dataclass


@dataclass
class UsageRecord:
    """One usage event."""
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    source: str = ""  # "llm_client" | "c4_cli" | "c4_sdk"
    phase: str = ""  # "c1" | "prototyping" | "winner_refine" | "runner_refine" | "learnings"


class UsageTracker:
    """Thread-safe accumulator for LLM token usage and cost."""

    def __init__(self):
        self._lock = threading.Lock()
        self._records: list[UsageRecord] = []
        self._current_phase: str = ""

    def set_phase(self, phase: str):
        """Set the current phase for subsequent records."""
        self._current_phase = phase

    def record(
        self,
        input_tokens: int = 0,
        output_tokens: int = 0,
        cost_usd: float = 0.0,
        source: str = "",
    ):
        """Record one usage event."""
        with self._lock:
            self._records.append(UsageRecord(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost_usd,
                source=source,
                phase=self._current_phase,
            ))

    def get_totals(self) -> dict:
        """Get aggregate totals."""
        with self._lock:
            total_in = sum(r.input_tokens for r in self._records)
            total_out = sum(r.output_tokens for r in self._records)
            total_cost = sum(r.cost_usd for r in self._records)
            return {
                "total_input_tokens": total_in,
                "total_output_tokens": total_out,
                "total_tokens": total_in + total_out,
                "total_cost_usd": round(total_cost, 4),
                "call_count": len(self._records),
            }

    def get_per_phase(self) -> dict:
        """Get breakdown by phase."""
        with self._lock:
            phases: dict[str, dict] = {}
            for r in self._records:
                phase = r.phase or "unknown"
                if phase not in phases:
                    phases[phase] = {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "call_count": 0}
                phases[phase]["input_tokens"] += r.input_tokens
                phases[phase]["output_tokens"] += r.output_tokens
                phases[phase]["cost_usd"] += r.cost_usd
                phases[phase]["call_count"] += 1
            # Round costs
            for p in phases.values():
                p["cost_usd"] = round(p["cost_usd"], 4)
            return phases

    def get_per_source(self) -> dict:
        """Get breakdown by source (llm_client vs c4_cli vs c4_sdk)."""
        with self._lock:
            sources: dict[str, dict] = {}
            for r in self._records:
                src = r.source or "unknown"
                if src not in sources:
                    sources[src] = {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "call_count": 0}
                sources[src]["input_tokens"] += r.input_tokens
                sources[src]["output_tokens"] += r.output_tokens
                sources[src]["cost_usd"] += r.cost_usd
                sources[src]["call_count"] += 1
            for s in sources.values():
                s["cost_usd"] = round(s["cost_usd"], 4)
            return sources

    def reset(self):
        """Clear all records (for testing or between runs)."""
        with self._lock:
            self._records.clear()
            self._current_phase = ""


# Singleton instance
usage_tracker = UsageTracker()
