"""
Central configuration for HASTE.

All configurable parameters should be defined here.
"""
import os
from pathlib import Path


class Config:
    """Central configuration class."""

    # API Keys (only needed for the SDK backend; the CLI backend uses the
    # locally authenticated `claude` binary)
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Model names
    DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "claude-sonnet-4-6")
    FAST_MODEL: str = os.getenv("FAST_MODEL", "claude-sonnet-4-6")
    SONNET_MODEL: str = "claude-sonnet-4-6"  # Keep reference for production

    # C1 Component settings
    C1_META_MODEL: str = os.getenv("C1_META_MODEL", FAST_MODEL)
    C1_PROFILE_MODEL: str = os.getenv("C1_PROFILE_MODEL", FAST_MODEL)
    C1_BASELINE_MODEL: str = os.getenv("C1_BASELINE_MODEL", FAST_MODEL)

    # C4 Component settings
    C4_MODEL: str = os.getenv("C4_MODEL", SONNET_MODEL)
    C4_MAX_RETRIES: int = int(os.getenv("C4_MAX_RETRIES", "3"))
    C4_BACKEND: str = os.getenv("C4_BACKEND", "cli")  # "sdk" or "cli"
    C4_CLI_OUTPUT_FORMAT: str = os.getenv("C4_CLI_OUTPUT_FORMAT", "stream-json")
    C4_CLI_PERMISSION_MODE: str = os.getenv("C4_CLI_PERMISSION_MODE", "bypassPermissions")
    C4_CLAUDE_BIN: str = os.getenv("C4_CLAUDE_BIN", "claude")

    # Meta-Agent settings
    META_AGENT_MODEL: str = os.getenv("META_AGENT_MODEL", SONNET_MODEL)

    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    MLE_BENCH_PATH: Path = PROJECT_ROOT / "mle-bench"
    EXPERIMENTS_DIR: Path = PROJECT_ROOT / "experiments"
    DATA_DIR: Path = PROJECT_ROOT / "data"
    SKILLS_DIR: Path = Path(os.getenv("HASTE_SKILLS_DIR", str(PROJECT_ROOT / "skills")))

    # Timeouts (in seconds)
    DEFAULT_TIMEOUT: int = int(os.getenv("DEFAULT_TIMEOUT", "3600"))
    COMPETITION_TIME_LIMIT_HOURS: float = float(
        os.getenv("COMPETITION_TIME_LIMIT_HOURS", "12")
    )

    @classmethod
    def validate(cls) -> None:
        """Validate required configuration."""
        # API key no longer required — all LLM calls go through CLI backend
        pass


# Create singleton instance
config = Config()
