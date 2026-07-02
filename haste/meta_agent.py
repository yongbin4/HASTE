"""
Meta-Agent: top-level orchestrator for the hierarchical architecture.

The meta-agent sits above domain agents and handles:
1. Competition assignment — group competitions by domain
2. Skill promotion — review learnings and promote up the hierarchy
3. Lifecycle management — spawn domain agents, run rounds, consolidate

The meta-agent does NOT execute experiments itself. It reads learnings
and experiment logs produced by domain agents, makes promotion decisions,
and writes abstracted learnings to the appropriate tier directories.

Communication channel: filesystem (skills/ directory).
"""

import json
import shutil
from pathlib import Path
from typing import Optional

from haste.competition_tagger import group_by_domain
from haste.config import config
from haste.domain_agent import DomainAgent, DomainAgentResult
from haste.llm_client import call_llm
from haste.skills.extractor import MetaSkillExtractor
from haste.skills.store import SkillStore
from haste.usage_tracker import usage_tracker


class MetaAgent:
    """
    Orchestrator that manages domain agents and skill promotion.

    Workflow (Section 3.2 of new_ideas.md):
    1. Receive list of competitions
    2. Group by domain
    3. Pick seeds (1 per domain, cold start)
    4. Run seeds → collect learnings
    5. Promote skills up the hierarchy
    6. Assign next competitions (agents now have accumulated skills)
    7. Repeat until all done
    """

    def __init__(
        self,
        api_key: str = None,
        skill_store: SkillStore = None,
        backend: str = "sdk",
        backend_kwargs: dict = None,
        flat_skills: bool = False,
    ):
        self.api_key = api_key or config.ANTHROPIC_API_KEY
        self.skill_store = skill_store or SkillStore(config.SKILLS_DIR)
        self.backend = backend
        self.backend_kwargs = backend_kwargs
        self.flat_skills = flat_skills

    async def run_all(
        self,
        competition_ids: list[str],
        output_dir: Path,
        max_iterations: int = 30,
        condition: str = "D",
        max_time_hours: float | None = None,
        skip_learnings: bool = False,
    ) -> dict:
        """
        Full orchestration: group, assign, run rounds, promote, consolidate.

        Unlike v2 where competitions are run independently, the meta-agent
        manages the FULL list and optimizes ordering for skill transfer.
        """
        print(f"\n{'='*80}")
        print(f"[META] Running HASTE on {len(competition_ids)} competition(s) (condition={condition})")
        print(f"[META] Skills directory: {self.skill_store.root}")
        print(f"{'='*80}\n")

        output_dir.mkdir(parents=True, exist_ok=True)

        # Save run metadata
        run_meta = {"condition": condition, "max_iterations": max_iterations, "num_competitions": len(competition_ids)}
        (output_dir / "run_meta.json").write_text(json.dumps(run_meta, indent=2))
        all_results: list[DomainAgentResult] = []
        submission_entries: list[dict] = []
        round_num = 0

        # 1. Group competitions by domain
        domain_groups = group_by_domain(competition_ids)
        print(f"[META] Domain groups:")
        for domain, comps in domain_groups.items():
            print(f"  {domain}: {comps}")

        # Build round queues: first competition per domain = seed, rest = remaining
        seeds: dict[str, str] = {}
        remaining: dict[str, list[str]] = {}
        for domain, comps in domain_groups.items():
            seeds[domain] = comps[0]
            remaining[domain] = comps[1:]

        # 2. Run seed round (cold start, no accumulated skills)
        round_num += 1
        print(f"\n{'='*60}")
        print(f"[META] === ROUND {round_num} (SEEDS — cold start) ===")
        print(f"{'='*60}")

        seed_results = await self._run_round(seeds, output_dir, max_iterations, condition, max_time_hours, skip_learnings)
        all_results.extend(seed_results)
        self._persist_results(seed_results, output_dir, submission_entries)

        # 3. Promote skills from seed round
        if seed_results and not skip_learnings:
            await self._promote_round_learnings(seed_results, round_num)

        # 4. Run remaining competitions in rounds
        while any(comps for comps in remaining.values()):
            round_num += 1
            next_batch: dict[str, str] = {}
            for domain, comps in remaining.items():
                if comps:
                    next_batch[domain] = comps.pop(0)

            if not next_batch:
                break

            print(f"\n{'='*60}")
            print(f"[META] === ROUND {round_num} (with accumulated skills) ===")
            print(f"{'='*60}")
            stats = self.skill_store.get_stats()
            print(f"[META] Skills available: {stats['global']} global, {stats['domain']}")

            round_results = await self._run_round(next_batch, output_dir, max_iterations, condition, max_time_hours, skip_learnings)
            all_results.extend(round_results)
            self._persist_results(round_results, output_dir, submission_entries)

            if round_results and not skip_learnings:
                await self._promote_round_learnings(round_results, round_num)

        # 5. Final consolidation
        print(f"\n{'='*60}")
        print(f"[META] === FINAL CONSOLIDATION ===")
        print(f"{'='*60}")
        final_stats = self.skill_store.get_stats()
        print(f"[META] Final skill counts: {final_stats}")

        # 6. submission.jsonl already written incrementally by _persist_results
        jsonl_path = output_dir / "submission.jsonl"

        # Save final usage data
        usage_totals = usage_tracker.get_totals()
        usage_by_phase = usage_tracker.get_per_phase()
        usage_by_source = usage_tracker.get_per_source()

        run_meta_final = {
            "condition": condition,
            "max_iterations": max_iterations,
            "num_competitions": len(competition_ids),
            "usage": usage_totals,
            "usage_by_phase": usage_by_phase,
            "usage_by_source": usage_by_source,
            "skill_stats": final_stats,
        }
        (output_dir / "run_meta.json").write_text(json.dumps(run_meta_final, indent=2))

        # Print summary
        print(f"\n{'='*80}")
        print(f"[META] SUMMARY")
        print(f"{'='*80}")
        for r in all_results:
            improvement = r.best_cv_score - r.baseline_score
            print(f"  {r.competition_id} ({r.domain}): {r.baseline_score:.4f} → {r.best_cv_score:.4f} ({improvement:+.4f})")
        print(f"\nTotal competitions: {len(all_results)}")
        print(f"Submission file: {jsonl_path}")
        print(f"\nToken usage: {usage_totals['total_tokens']:,} tokens, ${usage_totals['total_cost_usd']:.2f}")
        print(f"  By phase: {usage_by_phase}")

        return {
            "total_competitions": len(all_results),
            "results": [
                {
                    "competition_id": r.competition_id,
                    "domain": r.domain,
                    "baseline": r.baseline_score,
                    "best": r.best_cv_score,
                    "improvement": r.best_cv_score - r.baseline_score,
                }
                for r in all_results
            ],
            "skill_stats": final_stats,
            "submission_jsonl": str(jsonl_path),
            "usage": usage_totals,
        }

    def _persist_results(
        self,
        results: list[DomainAgentResult],
        output_dir: Path,
        submission_entries: list[dict],
    ):
        """Save summary + submission for each result and rewrite submission.jsonl."""
        for result in results:
            comp_dir = output_dir / result.competition_id
            comp_dir.mkdir(parents=True, exist_ok=True)

            summary = {
                "competition_id": result.competition_id,
                "domain": result.domain,
                "baseline_score": result.baseline_score,
                "best_cv_score": result.best_cv_score,
                "best_cv_std": result.best_cv_std,
                "improvement": result.best_cv_score - result.baseline_score,
                "total_iterations": result.total_iterations,
                "learnings_produced": len(result.learnings),
            }
            with open(comp_dir / "summary.json", "w") as f:
                json.dump(summary, f, indent=2)

            if result.submission_path and result.submission_path.exists():
                dest = comp_dir / "submission.csv"
                shutil.copy2(result.submission_path, dest)
                submission_entries.append({
                    "competition_id": result.competition_id,
                    "submission_path": str(dest.resolve()),
                })

        # Rewrite submission.jsonl with all entries so far
        jsonl_path = output_dir / "submission.jsonl"
        with open(jsonl_path, "w") as f:
            for entry in submission_entries:
                f.write(json.dumps(entry) + "\n")

    async def _run_round(
        self,
        assignments: dict[str, str],
        output_dir: Path,
        max_iterations: int,
        condition: str = "D",
        max_time_hours: float | None = None,
        skip_learnings: bool = False,
    ) -> list[DomainAgentResult]:
        """
        Run one competition per domain agent.

        Currently sequential. Cross-domain parallelism is a future optimization.
        """
        results = []
        for domain, comp_id in assignments.items():
            print(f"\n[META] Assigning {comp_id} to {domain} agent (condition={condition})")

            workspace = output_dir / comp_id / "experiments"
            workspace.mkdir(parents=True, exist_ok=True)

            agent = DomainAgent(
                domain=domain,
                skill_store=self.skill_store,
                api_key=self.api_key,
                backend=self.backend,
                backend_kwargs=self.backend_kwargs,
                workspace_dir=workspace,
                flat_skills=self.flat_skills,
            )

            try:
                result = await agent.run_competition(comp_id, max_iterations, condition, max_time_hours, skip_learnings=skip_learnings)
                results.append(result)
            except Exception as e:
                print(f"[META] Error on {comp_id}: {e}")
                import traceback
                traceback.print_exc()
                # Persist partial result from whatever experiments completed before the crash
                partial = self._recover_partial_result(comp_id, domain, workspace)
                if partial:
                    results.append(partial)
                    print(f"[META] Recovered partial result for {comp_id}: best_score={partial.best_cv_score}")

        return results

    def _recover_partial_result(
        self, comp_id: str, domain: str, workspace: Path
    ) -> Optional[DomainAgentResult]:
        """Scan experiment directory for best score achieved before a crash."""
        best_score = None
        best_submission = None
        total_iters = 0

        for results_json in workspace.rglob("results.json"):
            try:
                data = json.loads(results_json.read_text())
                score = data.get("cv_score")
                if score is not None:
                    total_iters += 1
                    if best_score is None or score > best_score:
                        best_score = score
                        # Check for submission.csv in the same directory
                        sub = results_json.parent / "submission.csv"
                        if sub.exists():
                            best_submission = sub
            except (json.JSONDecodeError, OSError):
                continue

        if best_score is None:
            return None

        return DomainAgentResult(
            competition_id=comp_id,
            domain=domain,
            best_cv_score=best_score,
            best_cv_std=0.0,
            baseline_score=best_score,  # unknown; use best as proxy
            total_iterations=total_iters,
            submission_path=best_submission,
        )

    async def _promote_round_learnings(
        self,
        results: list[DomainAgentResult],
        round_num: int,
    ):
        """
        Skill Abstractor: review learnings from all domain agents and promote.

        For each learning (Section 5.2 of new_ideas.md):
        1. Already covered by existing global/domain learning? → skip
        2. Too competition-specific? → leave in competition/ tier
        3. Abstractable to domain? → write abstracted version to domain/
        4. Abstractable to global? → write abstracted version to global/
        """
        all_learnings = []
        for result in results:
            for meta, body in result.learnings:
                all_learnings.append({
                    "meta": meta,
                    "body": body,
                    "domain": result.domain,
                    "competition_id": result.competition_id,
                })

        if not all_learnings:
            print(f"[META] No learnings to promote in round {round_num}")
            return

        print(f"[META] Evaluating {len(all_learnings)} learnings for promotion...")

        # Build existing skills context for dedup
        existing_global = self.skill_store.load_tier("global")
        existing_text = ""
        if existing_global:
            existing_text = "## Existing Global Learnings\n"
            for m, b in existing_global:
                existing_text += f"- [{m.name}] {b[:100]}\n"

        for domain in {l["domain"] for l in all_learnings}:
            existing_domain = self.skill_store.load_tier("domain", domain=domain)
            if existing_domain:
                existing_text += f"\n## Existing {domain} Learnings\n"
                for m, b in existing_domain:
                    existing_text += f"- [{m.name}] {b[:100]}\n"

        # Build learnings text for LLM evaluation
        learnings_text = ""
        for i, l in enumerate(all_learnings):
            learnings_text += f"\n### Learning {i+1} (from {l['domain']} agent, competition: {l['competition_id']})\n"
            learnings_text += f"Proposed tier: {l['meta'].status}\n"
            learnings_text += f"{l['body'][:300]}\n"

        prompt = f"""You are reviewing ML learnings produced by domain agents after completing competitions.
Your job is to decide which learnings should be promoted up the skill hierarchy.

{existing_text}

## New Learnings to Evaluate
{learnings_text}

## Promotion Rules
For each learning, decide:
1. **"skip"** — Already covered by an existing learning, or too obvious
2. **"competition"** — Too specific to this one competition (dataset quirks, specific row indices, etc.)
3. **"domain"** — Generalizable to similar tasks in this domain. Abstract it.
4. **"global"** — Universally useful across all ML tasks. Abstract it further.
5. **"conflict"** — This learning CONTRADICTS an existing learning. Note the conditions under which each holds.

## CRITICAL: Promotion Quality Standards
- **Be selective.** Promote AT MOST 50% of learnings. Most learnings are competition-specific.
- **"abstracted_body" is REQUIRED** for every "domain" or "global" decision. Never omit it.
- Abstractions MUST NOT mention specific competition names, dataset names, or exact score values.
  Bad: "On aerial-cactus, AUC reached 0.9997"
  Good: "When AUC is near ceiling (>0.999), further refinement yields diminishing returns"
- Saturation-specific learnings (score near ceiling, delta=0) should stay at "competition"
  tier unless the underlying principle applies broadly regardless of score range.
- Learnings about a single experiment's failure mode are "competition"-tier, not "domain".

For "conflict" decisions, provide both the conflicting existing learning ID and a condition annotation
explaining when each learning applies.

Respond with EXACTLY this JSON:
```json
{{
    "decisions": [
        {{
            "learning_index": 1,
            "action": "domain",
            "abstracted_body": "General principle without competition-specific details"
        }},
        {{
            "learning_index": 2,
            "action": "skip",
            "reason": "Already covered by GLOBAL-001"
        }},
        {{
            "learning_index": 3,
            "action": "conflict",
            "conflicts_with": "TAB-001",
            "condition_annotation": "Works when dataset has < 100 features. Does NOT work when features > 500 (already feature-rich)."
        }}
    ]
}}
```
"""

        text = await call_llm(prompt)

        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                data = json.loads(text[start:end])
                decisions = data.get("decisions", [])

                promoted_count = 0
                for decision in decisions:
                    idx = decision.get("learning_index", 0) - 1
                    if idx < 0 or idx >= len(all_learnings):
                        continue

                    action = decision.get("action", "skip")
                    learning = all_learnings[idx]

                    if action in ("domain", "global"):
                        abstracted = decision.get("abstracted_body")
                        if not abstracted:
                            print(f"[META] Skipping {learning['meta'].name}: no abstracted_body")
                            continue
                        self.skill_store.save_learning(
                            tier=action,
                            domain=learning["domain"],
                            comp_id=learning["competition_id"],
                            metadata=learning["meta"],
                            body=f"# {learning['meta'].name}\n\n{abstracted}",
                        )
                        promoted_count += 1
                        print(f"[META] Promoted {learning['meta'].name} → {action}")

                    elif action == "conflict":
                        # Save the new learning with condition annotation
                        condition = decision.get("condition_annotation", "")
                        conflicts_with = decision.get("conflicts_with", "unknown")
                        annotated_body = (
                            f"# {learning['meta'].name}\n\n"
                            f"{learning['body']}\n\n"
                            f"**CONFLICT with {conflicts_with}:** {condition}"
                        )
                        self.skill_store.save_learning(
                            tier="domain",
                            domain=learning["domain"],
                            comp_id=learning["competition_id"],
                            metadata=learning["meta"],
                            body=annotated_body,
                        )
                        promoted_count += 1
                        print(f"[META] Conflict: {learning['meta'].name} vs {conflicts_with} — both kept with conditions")

                print(f"[META] Promoted {promoted_count}/{len(all_learnings)} learnings")

        except (json.JSONDecodeError, KeyError) as e:
            print(f"[META] Error parsing promotion decisions: {e}")

        # Extract and save meta-skills (search space + refinement hints)
        self._extract_meta_skills(results)

    def _extract_meta_skills(self, results: list[DomainAgentResult]):
        """
        Extract search space skills and refinement hints from prototype/refinement logs.

        These new skill types enable warm-start optimization:
        - commitment_prior: which checkpoints to test vs skip
        - refinement_hint: which knobs to tune first per model family
        """
        extractor = MetaSkillExtractor()

        for result in results:
            # Extract search space skills from prototype log
            if hasattr(result, "prototype_log") and result.prototype_log:
                ss_skills = extractor.extract_search_space_skills(
                    prototype_log=result.prototype_log,
                    domain=result.domain,
                    competition_id=result.competition_id,
                )
                ss_skills = [
                    (m, b) for m, b in ss_skills
                    if m.score_variance and m.score_variance > 0.0
                ]
                for meta, body in ss_skills:
                    self.skill_store.save_learning(
                        tier="domain",
                        domain=result.domain,
                        comp_id=result.competition_id,
                        metadata=meta,
                        body=body,
                    )
                if ss_skills:
                    print(f"[META] Extracted {len(ss_skills)} search space skills from {result.competition_id}")

            # Extract refinement hints from refinement log
            if hasattr(result, "refinement_log") and result.refinement_log:
                # Determine model family from prototype results
                model_family = None
                if result.prototype_log:
                    for entry in result.prototype_log:
                        if entry.get("checkpoint") == "CP1_model_family":
                            model_family = entry.get("winner", "unknown")
                            break

                rh_skills = extractor.extract_refinement_hints(
                    refinement_log=result.refinement_log,
                    domain=result.domain,
                    competition_id=result.competition_id,
                    model_family=model_family,
                )
                for meta, body in rh_skills:
                    self.skill_store.save_learning(
                        tier="domain",
                        domain=result.domain,
                        comp_id=result.competition_id,
                        metadata=meta,
                        body=body,
                    )
                if rh_skills:
                    print(f"[META] Extracted {len(rh_skills)} refinement hints from {result.competition_id}")
