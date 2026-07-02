"""
Skill file schema: structured metadata + markdown body.

Skill files use YAML frontmatter (--- delimited) followed by a markdown body.
This module provides parsing and serialization for that format.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class SkillMetadata:
    """Metadata header for a skill file."""

    name: str  # e.g., "TAB-001", "GLOBAL-003", "META-TAB-003"
    domain: str  # "tabular" | "vision" | "nlp" | "global"
    type: str  # "technique" | "commitment_prior" | "refinement_hint" | "triangulation" | ...
    evidence_count: int = 1
    source_competitions: list[str] = field(default_factory=list)
    status: str = "candidate"  # "candidate" | "domain" | "global"
    created: str = ""  # ISO date string
    # New fields for search space skills (commitment_prior)
    checkpoint: Optional[str] = None  # e.g., "CP1_model_family"
    score_variance: Optional[float] = None  # spread from prototyping
    # New fields for refinement hints
    model_family: Optional[str] = None  # e.g., "lightgbm", "catboost"
    hit_rate: Optional[float] = None  # how often this param helped (0-1)

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "domain": self.domain,
            "type": self.type,
            "evidence_count": self.evidence_count,
            "source_competitions": self.source_competitions,
            "status": self.status,
            "created": self.created,
        }
        # Only include optional fields if set
        if self.checkpoint is not None:
            d["checkpoint"] = self.checkpoint
        if self.score_variance is not None:
            d["score_variance"] = self.score_variance
        if self.model_family is not None:
            d["model_family"] = self.model_family
        if self.hit_rate is not None:
            d["hit_rate"] = self.hit_rate
        return d


def parse_skill_file(path: Path) -> tuple[SkillMetadata, str]:
    """
    Parse a skill file with YAML frontmatter + markdown body.

    Format:
        ---
        name: TAB-001
        domain: tabular
        ...
        ---
        # Skill title
        Body text...

    Returns:
        (SkillMetadata, body_text)
    """
    text = path.read_text()
    return parse_skill_text(text)


def parse_skill_text(text: str) -> tuple[SkillMetadata, str]:
    """Parse skill content from a string (for testing without filesystem)."""
    if not text.startswith("---"):
        raise ValueError("Skill file must start with '---' YAML frontmatter delimiter")

    # Split on second '---'
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Skill file must have closing '---' delimiter for frontmatter")

    frontmatter_raw = parts[1].strip()
    body = parts[2].strip()

    data = yaml.safe_load(frontmatter_raw)
    if not isinstance(data, dict):
        raise ValueError(f"Frontmatter must be a YAML mapping, got {type(data)}")

    metadata = SkillMetadata(
        name=data["name"],
        domain=data["domain"],
        type=data["type"],
        evidence_count=data.get("evidence_count", 1),
        source_competitions=data.get("source_competitions", []),
        status=data.get("status", "candidate"),
        created=data.get("created", ""),
        checkpoint=data.get("checkpoint"),
        score_variance=data.get("score_variance"),
        model_family=data.get("model_family"),
        hit_rate=data.get("hit_rate"),
    )
    return metadata, body


def serialize_skill_file(metadata: SkillMetadata, body: str) -> str:
    """Render a skill file with YAML frontmatter + markdown body."""
    frontmatter = yaml.dump(
        metadata.to_dict(),
        default_flow_style=False,
        sort_keys=False,
        allow_unicode=True,
    ).strip()
    return f"---\n{frontmatter}\n---\n\n{body}\n"
