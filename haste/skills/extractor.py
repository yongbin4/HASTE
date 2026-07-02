"""
Meta-Skill Extractor: extract search space skills and refinement hints.

After each competition, this module reads the prototype_log and refinement_log
to produce two new types of skills:

1. **commitment_prior** (search space skills):
   - Per-checkpoint variance data: was the spread high or low?
   - High spread → always test this checkpoint
   - Low spread → skip prototyping, use the default winner

2. **refinement_hint**:
   - Which parameters had high delta during micro-refinement?
   - Per model family: "learning_rate reduction helped 3/3 competitions"
   - This guides future refinement to high-value knobs first
"""

from datetime import date
from typing import Optional

from haste.skills.schema import SkillMetadata

# Threshold for "high variance" vs "low variance" checkpoint
SPREAD_THRESHOLD = 0.01  # 1% spread = meaningful difference between options


class MetaSkillExtractor:
    """Extract commitment_prior and refinement_hint skills from logs."""

    def extract_search_space_skills(
        self,
        prototype_log: list[dict],
        domain: str,
        competition_id: str,
    ) -> list[tuple[SkillMetadata, str]]:
        """
        From prototype_log, compute per-checkpoint variance.

        Each checkpoint entry in the log has:
        - checkpoint: name (e.g., "CP1_model_family")
        - spread: float (max - min score across options)
        - winner: description of winning option
        - options: list of tested options with scores

        Returns list of (SkillMetadata, body) for commitment_prior skills.
        """
        skills = []

        for i, entry in enumerate(prototype_log, 1):
            cp_name = entry.get("checkpoint", f"CP{i}")
            spread = entry.get("spread", 0.0)
            winner = entry.get("winner", "unknown")
            options = entry.get("options", [])

            if spread is None:
                continue
            if not options or (spread == 0.0 and winner in (None, "unknown")):
                continue

            # Classify as high or low variance
            is_high = spread > SPREAD_THRESHOLD
            variance_label = "HIGH" if is_high else "LOW"

            # Build skill body
            body_lines = [
                f"# {cp_name}: {variance_label} variance on {domain}",
                f"",
                f"Spread: {spread:.4f} across {len(options)} options.",
            ]

            if is_high:
                body_lines.append("Always prototype this checkpoint — the choice matters.")
            else:
                body_lines.append(f"Skip prototyping. Default to: {winner}")

            # Add option details
            if options:
                body_lines.append("")
                body_lines.append("Options tested:")
                for opt in options:
                    score_str = f"{opt['score']:.4f}" if opt.get("score") is not None else "FAILED"
                    body_lines.append(f"  - {opt.get('option', '?')[:60]}: {score_str}")

            meta = SkillMetadata(
                name=f"META-{domain.upper()[:3]}-{competition_id[:8]}-{i:03d}",
                domain=domain,
                type="commitment_prior",
                evidence_count=1,
                source_competitions=[competition_id],
                status="candidate",
                created=str(date.today()),
                checkpoint=cp_name,
                score_variance=spread,
            )

            skills.append((meta, "\n".join(body_lines)))

        return skills

    def extract_refinement_hints(
        self,
        refinement_log: list[dict],
        domain: str,
        competition_id: str,
        model_family: Optional[str] = None,
    ) -> list[tuple[SkillMetadata, str]]:
        """
        From refinement_log, identify which parameters had the highest deltas.

        The refinement_log has entries like:
        - tier: int
        - description: "Reduce learning_rate from 0.1 to 0.05"
        - delta: float
        - status: "kept" or "reverted"

        Returns list of (SkillMetadata, body) for refinement_hint skills.
        """
        if not refinement_log:
            return []

        # Separate kept vs reverted changes
        kept = [e for e in refinement_log if e.get("status") == "kept" and e.get("delta")]
        reverted = [e for e in refinement_log if e.get("status") == "reverted"]

        if not kept and not reverted:
            return []

        # Sort kept by absolute delta (most impactful first)
        kept.sort(key=lambda e: abs(e.get("delta", 0)), reverse=True)

        # Build the hint body
        model_label = model_family or "unknown model"
        body_lines = [
            f"# {model_label} micro-tuning on {domain}",
            "",
        ]

        if kept:
            body_lines.append("High-value changes (KEPT):")
            for e in kept[:5]:  # Top 5
                desc = e.get("description", e.get("technique", "?"))[:80]
                delta = e.get("delta", 0)
                tier = e.get("tier", "?")
                body_lines.append(f"  - [Tier {tier}] {desc} ({delta:+.4f})")

        if reverted:
            body_lines.append("")
            body_lines.append("Low-value changes (REVERTED — do not revisit):")
            for e in reverted[:5]:
                desc = e.get("description", e.get("technique", "?"))[:80]
                body_lines.append(f"  - {desc}")

        # Compute hit rate
        total = len(kept) + len(reverted)
        hit_rate = len(kept) / total if total > 0 else 0

        body_lines.append(f"")
        body_lines.append(f"Hit rate: {len(kept)}/{total} changes improved the score ({hit_rate:.0%})")
        if kept:
            body_lines.append(f"Try these first: {', '.join(e.get('description', '?')[:40] for e in kept[:3])}")

        meta = SkillMetadata(
            name=f"REFINE-{domain.upper()[:3]}-{competition_id[:8]}-001",
            domain=domain,
            type="refinement_hint",
            evidence_count=1,
            source_competitions=[competition_id],
            status="candidate",
            created=str(date.today()),
            model_family=model_family,
            hit_rate=hit_rate,
        )

        return [(meta, "\n".join(body_lines))]
