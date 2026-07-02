"""
Skill Store: 3-tier filesystem-based skill management.

Manages plain text learnings organized in three tiers:
- global/     — loaded by ALL agents, universally useful insights
- domain/     — loaded by matching domain agent (tabular, vision, nlp)
- competition/ — ephemeral, per-competition learnings

Agents load their relevant tiers via simple file concatenation.
Promotion is handled by the Meta-Agent (not evidence-count-gated).

Directory layout:
    skills/
    ├── global/
    │   ├── GLOBAL-001.md
    │   └── ...
    ├── domain/
    │   ├── tabular/
    │   ├── vision/
    │   └── nlp/
    └── competition/
        └── {competition_id}/
            ├── learning_001.md
            └── experiment_log.json
"""

import json
from pathlib import Path
from typing import Optional

from .schema import SkillMetadata, parse_skill_file, serialize_skill_file


class SkillStore:
    """3-tier filesystem manager for learnings."""

    DOMAINS = ("tabular", "vision", "nlp")

    def __init__(self, skills_dir: Path):
        self.root = skills_dir
        self._ensure_dirs()

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    def load_for_agent(self, domain: str, comp_id: str = None, flat: bool = False) -> str:
        """
        Load all relevant skills for a domain agent as a single text block.

        Loads: global + domain/{domain} + competition/{comp_id} (if provided).
        If flat=True, loads ALL domain and competition skills regardless of scoping.
        Groups skills by type: technique, search space (commitment_prior),
        refinement hints.
        Returns concatenated text ready to include in LLM prompt.
        """
        # Collect all skills from relevant tiers
        all_skills = []
        all_skills.extend(self._collect_learnings(self.root / "global"))

        if flat:
            for d in self.DOMAINS:
                all_skills.extend(self._collect_learnings(self.root / "domain" / d))
            comp_dir = self.root / "competition"
            if comp_dir.exists():
                for comp_subdir in sorted(comp_dir.iterdir()):
                    if comp_subdir.is_dir():
                        all_skills.extend(self._collect_learnings(comp_subdir))
        else:
            all_skills.extend(self._collect_learnings(self.root / "domain" / domain))
            if comp_id:
                all_skills.extend(
                    self._collect_learnings(self.root / "competition" / comp_id)
                )

        if not all_skills:
            return ""

        # Group by type
        techniques = []
        search_space = []
        refinement_hints = []
        other = []

        for meta, body in all_skills:
            if meta.type == "commitment_prior":
                search_space.append((meta, body))
            elif meta.type == "refinement_hint":
                refinement_hints.append((meta, body))
            elif meta.type == "technique":
                techniques.append((meta, body))
            else:
                other.append((meta, body))

        sections = []

        if techniques or other:
            sections.append("## Technique Learnings (what worked/failed in past competitions)")
            for meta, body in techniques + other:
                sections.append(f"### {meta.name}\n{body}")

        if search_space:
            sections.append("\n## Search Space Skills (which design choices matter)")
            for meta, body in search_space:
                cp_info = f" [{meta.checkpoint}]" if meta.checkpoint else ""
                var_info = f" (variance={meta.score_variance:.4f})" if meta.score_variance is not None else ""
                sections.append(f"### {meta.name}{cp_info}{var_info}\n{body}")

        if refinement_hints:
            sections.append("\n## Refinement Hints (which knobs to tune per model)")
            for meta, body in refinement_hints:
                model_info = f" [{meta.model_family}]" if meta.model_family else ""
                sections.append(f"### {meta.name}{model_info}\n{body}")

        return "\n\n".join(sections)

    def load_tier(
        self, tier: str, domain: str = None, comp_id: str = None
    ) -> list[tuple[SkillMetadata, str]]:
        """Load all skills from a specific tier."""
        if tier == "global":
            return self._collect_learnings(self.root / "global")
        elif tier == "domain" and domain:
            return self._collect_learnings(self.root / "domain" / domain)
        elif tier == "competition" and comp_id:
            return self._collect_learnings(self.root / "competition" / comp_id)
        return []

    def get_experiment_log(self, comp_id: str) -> list[dict]:
        """Read structured experiment log for a competition."""
        log_path = self.root / "competition" / comp_id / "experiment_log.json"
        if log_path.exists():
            return json.loads(log_path.read_text())
        return []

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def save_learning(
        self,
        tier: str,
        domain: str,
        comp_id: str,
        metadata: SkillMetadata,
        body: str,
    ) -> Path:
        """Write a learning file to the appropriate tier directory."""
        if tier == "global":
            directory = self.root / "global"
            metadata.status = "global"
        elif tier == "domain":
            directory = self.root / "domain" / domain
            metadata.status = "domain"
        elif tier == "competition":
            directory = self.root / "competition" / comp_id
            directory.mkdir(parents=True, exist_ok=True)
            metadata.status = "candidate"
        else:
            raise ValueError(f"Unknown tier: {tier}")

        path = directory / f"{metadata.name}.md"
        path.write_text(serialize_skill_file(metadata, body))
        return path

    def promote(
        self,
        skill_name: str,
        from_tier: str,
        to_tier: str,
        domain: str,
        comp_id: str = None,
        abstracted_body: str = None,
    ) -> Optional[Path]:
        """
        Move a learning up the hierarchy.

        Reads the original, optionally replaces body with abstracted version,
        writes to target tier, removes from source.
        """
        # Find source file
        if from_tier == "competition" and comp_id:
            source_dir = self.root / "competition" / comp_id
        elif from_tier == "domain":
            source_dir = self.root / "domain" / domain
        else:
            return None

        source_path = source_dir / f"{skill_name}.md"
        if not source_path.exists():
            return None

        meta, body = parse_skill_file(source_path)

        # Use abstracted body if provided
        if abstracted_body:
            body = abstracted_body

        # Strip comp-id from filename when promoting up the hierarchy so
        # promoted skills don't leak a source competition's id into domain/global.
        if to_tier in ("domain", "global"):
            import hashlib
            h = hashlib.sha1(body.encode()).hexdigest()[:6]
            scope = to_tier.upper()
            meta.name = f"{meta.type.upper()[:4]}-{scope}-{domain.upper()[:3]}-{h}"

        # Write to target tier
        dest_path = self.save_learning(to_tier, domain, comp_id, meta, body)

        # Remove from source
        source_path.unlink()

        return dest_path

    def save_experiment_log(self, comp_id: str, history: list[dict]):
        """Save structured experiment log for a competition."""
        comp_dir = self.root / "competition" / comp_id
        comp_dir.mkdir(parents=True, exist_ok=True)
        log_path = comp_dir / "experiment_log.json"
        log_path.write_text(json.dumps(history, indent=2))

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def get_stats(self) -> dict:
        """Return counts of learnings per tier."""
        return {
            "global": len(self._collect_learnings(self.root / "global")),
            "domain": {
                d: len(self._collect_learnings(self.root / "domain" / d))
                for d in self.DOMAINS
            },
            "competitions": len(
                list((self.root / "competition").iterdir())
            ) if (self.root / "competition").exists() else 0,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _collect_learnings(self, directory: Path) -> list[tuple[SkillMetadata, str]]:
        """Collect all skill files from a directory."""
        if not directory.exists():
            return []
        results = []
        for path in sorted(directory.glob("*.md")):
            try:
                results.append(parse_skill_file(path))
            except (ValueError, KeyError):
                continue
        return results

    def _ensure_dirs(self):
        """Create skill store directory structure."""
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "global").mkdir(exist_ok=True)
        for domain in self.DOMAINS:
            (self.root / "domain" / domain).mkdir(parents=True, exist_ok=True)
        (self.root / "competition").mkdir(exist_ok=True)
