"""
Domain Agent: per-domain worker for the hierarchical architecture.

Each domain agent specializes in one domain (tabular, vision, NLP).
It runs the full pipeline: C1 → Prototyping → Tiered Refinement → Runner-up → Ensemble → Learnings.

Lifecycle per competition:
1. Load skills: global/ + domain/{my_domain}/ + competition/{comp_id}/
2. Run C1: understand competition (template + subsample, no execution)
3. Select active checkpoints (skip low-variance ones if search space skills exist)
4. Prototyping: test each checkpoint dimension on 25% data
5. Winner refinement: full-fidelity tiered micro-refinement (budget: 15)
6. Runner-up refinement: same with 2nd model (budget: 8)
7. Ensemble winner + runner-up (rank average if diverse)
8. Produce learnings + save prototype_log + refinement_log
"""

import json
import time
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

from haste.coding_agent.agent import CodingAgent
from haste.coding_agent.schemas import ExperimentSpec, RetryConfig
from haste.config import config
from haste.llm_client import call_llm
from haste.skills.schema import SkillMetadata
from haste.skills.store import SkillStore
from haste.understanding.pipeline import (
    CompetitionUnderstanding,
)
from haste.understanding.schemas import C1Output
from haste.usage_tracker import usage_tracker


@dataclass
class RefinementResult:
    """Output from a refinement loop."""

    best_score: float = 0.0
    best_code: str = ""
    experiment_history: list[dict] = field(default_factory=list)
    submission_path: Optional[Path] = None
    oof_path: Optional[Path] = None
    tier_summaries: list[str] = field(default_factory=list)
    total_iterations_used: int = 0
    kept_checkpoints: list[dict] = field(default_factory=list)


@dataclass
class DomainAgentResult:
    """Output from a domain agent's competition run."""

    competition_id: str
    domain: str
    best_cv_score: float
    best_cv_std: float
    baseline_score: float
    experiment_history: list[dict] = field(default_factory=list)
    learnings: list[tuple[SkillMetadata, str]] = field(default_factory=list)
    submission_path: Optional[Path] = None
    oof_predictions_path: Optional[Path] = None
    total_iterations: int = 0
    best_checkpoints: list[dict] = field(default_factory=list)
    ensemble_method: str = "single_best"
    # Fields for the prototyping loop
    prototype_log: list[dict] = field(default_factory=list)
    refinement_log: list[dict] = field(default_factory=list)
    runner_up_score: Optional[float] = None


class DomainAgent:
    """
    Per-domain worker that runs competitions with prototype-gated commitment.

    Pipeline: C1 (template) → Prototyping → Winner refinement → Runner-up → Ensemble → Learnings.
    Skills are loaded as DIRECT CONTEXT for both prototype option generation
    and refinement proposal prompts.
    """

    # Default budget split (Phase 0 uses ~3, rest for refinement)
    DEFAULT_WINNER_BUDGET = 20
    DEFAULT_RUNNER_BUDGET = 6

    def __init__(
        self,
        domain: str,
        skill_store: SkillStore,
        api_key: str = None,
        backend: str = "sdk",
        backend_kwargs: dict = None,
        workspace_dir: Path = None,
        flat_skills: bool = False,
    ):
        self.domain = domain
        self.skill_store = skill_store
        self.api_key = api_key or config.ANTHROPIC_API_KEY
        self.backend = backend
        self.backend_kwargs = backend_kwargs
        self.workspace_dir = workspace_dir or Path.cwd() / "experiments"
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.flat_skills = flat_skills

    async def run_competition(
        self,
        competition_id: str,
        max_iterations: int = 30,
        condition: str = "D",
        max_time_hours: float | None = None,
        skip_learnings: bool = False,
    ) -> DomainAgentResult:
        """
        Full per-competition pipeline with prototype-gated commitment.

        Args:
            competition_id: MLE-Bench competition ID
            max_iterations: Total budget ceiling (split across winner + runner-up)
            condition: Ablation condition controlling which components are active:
                A = legacy baseline (legacy linear loop, no prototyping, no tiered refinement)
                B = prototype + commit only (no tiered refinement)
                C = tiered refinement only (no prototyping, baseline from C1 template defaults)
                D = full system (prototype + tiered refine + runner-up + meta-skills)
                E = force-branch (prototype, then both top-2 get full winner budget)
            max_time_hours: Wall-clock time limit for this competition (None = use config default)
        """
        use_prototyping = condition in ("B", "D", "E")
        use_tiered_refinement = condition in ("C", "D", "E")
        use_runner_up = condition in ("D", "E")

        time_limit_hours = max_time_hours or config.COMPETITION_TIME_LIMIT_HOURS
        time_limit_secs = time_limit_hours * 3600

        print(f"\n[{self.domain}] Starting competition: {competition_id} (condition={condition}, time_limit={time_limit_hours}h)")
        start_time = time.time()

        def _time_remaining() -> float:
            """Seconds remaining before the competition time limit."""
            return time_limit_secs - (time.time() - start_time)

        def _over_time(phase_name: str) -> bool:
            """Check if time limit exceeded; log and return True if so."""
            remaining = _time_remaining()
            if remaining <= 0:
                elapsed_h = (time.time() - start_time) / 3600
                print(f"[{self.domain}] TIME LIMIT reached before {phase_name} "
                      f"({elapsed_h:.1f}h / {time_limit_hours}h) — saving partial results")
                return True
            return False

        # ── GPU detection for vision ──────────────────────────────────
        has_gpu = False
        if self.domain == "vision":
            import subprocess as _sp
            try:
                out = _sp.run(
                    ["python3", "-c", "import torch; print(torch.cuda.is_available())"],
                    capture_output=True, timeout=10,
                )
                has_gpu = out.stdout.strip() == b"True"
            except Exception:
                pass

            if not has_gpu:
                print(f"[{self.domain}] ⚠️  No GPU detected")

        # ── 1. Load skills ─────────────────────────────────────────────
        usage_tracker.set_phase("c1")
        skills_text = self.skill_store.load_for_agent(self.domain, competition_id, flat=self.flat_skills)
        if skills_text:
            mode = "flat/all" if self.flat_skills else "tiered"
            print(f"[{self.domain}] Loaded skills ({len(skills_text)} chars, {mode})")
        else:
            print(f"[{self.domain}] No skills available (cold start)")

        # ── 2. C1: Understand competition (template + subsample, no execution) ──
        print(f"[{self.domain}] Running C1: Competition Understanding...")
        c1 = CompetitionUnderstanding(
            api_key=self.api_key,
            backend=self.backend,
            backend_kwargs=self.backend_kwargs,
            workspace_dir=self.workspace_dir,
        )
        c1_output = await c1.understand_competition(competition_id)
        metric_dir = c1_output.competition_meta.metric_direction

        # ── Shared: create CodingAgent ─────────────────────────────────
        coding_agent = CodingAgent(
            api_key=self.api_key,
            workspace_dir=self.workspace_dir,
            model=config.C4_MODEL,
            backend=self.backend,
            backend_kwargs=self.backend_kwargs,
        )

        # Initialize result tracking
        proto_output = None
        winner_result = None
        runner_result = None
        baseline_score = 0.0
        best_score = 0.0
        best_code = ""
        submission_path = None
        oof_path = None
        runner_up_score = None
        all_history = []
        prototype_log = []
        tier_summaries = []

        # ── 3. Phase 0: Quick model selection (conditions B, D, E) ────
        usage_tracker.set_phase("prototyping")
        timed_out = _over_time("Phase 0")
        if use_prototyping and not timed_out:
            print(f"\n[{self.domain}] Phase 0: Quick Model Selection (3 models, full data, 1-fold)")
            phase0_result = await self._run_phase0(
                coding_agent=coding_agent,
                competition_id=competition_id,
                c1_output=c1_output,
                skills_text=skills_text,
                template_code=c1_output.template_output.script_template,
                has_gpu=has_gpu if self.domain == "vision" else True,
                time_remaining_fn=_time_remaining,
            )

            baseline_score = phase0_result.get("baseline_score", 0.0)
            best_code = phase0_result["best_code"]
            prototype_log = phase0_result.get("log", [])

            # Store runner-up info for later
            if phase0_result.get("runner_up_code"):
                # Create a lightweight proto_output-like object for runner-up phase
                from types import SimpleNamespace
                proto_output = SimpleNamespace(
                    runner_up_model=phase0_result.get("runner_up_name"),
                    runner_up_model_code=phase0_result.get("runner_up_code"),
                    committed_pipeline_code=best_code,
                    best_prototype_score=phase0_result.get("best_score", 0.0),
                    checkpoint_results=[],
                )

            print(f"[{self.domain}] Phase 0 complete: best={phase0_result.get('best_score', 0):.4f}")
        else:
            # Conditions A and C: use the template defaults as starting code
            best_code = c1_output.template_output.script_template

        # ── 4. Refinement phase ────────────────────────────────────────
        usage_tracker.set_phase("winner_refine")
        if not timed_out:
            timed_out = _over_time("winner refinement")
        if not timed_out and condition in ("C", "D", "E"):
            # Enhanced loop: legacy-loop simplicity + soft tier guidance
            winner_budget = self._compute_winner_budget(max_iterations)
            print(f"\n[{self.domain}] Phase: Free Iteration with Soft Tiers (budget={winner_budget})")

            winner_result = await self._run_enhanced_loop(
                coding_agent=coding_agent,
                competition_id=competition_id,
                c1_output=c1_output,
                skills_text=skills_text,
                current_code=best_code,
                max_iterations=winner_budget,
                initial_score=proto_output.best_prototype_score if proto_output else 0.0,
                time_remaining_fn=_time_remaining,
            )

            best_score = winner_result.best_score
            best_code = winner_result.best_code
            submission_path = getattr(winner_result, 'submission_path', None)
            oof_path = getattr(winner_result, 'oof_path', None)
            all_history = winner_result.experiment_history.copy()
            tier_summaries = []

            print(f"[{self.domain}] Winner score: {best_score:.4f} ({winner_result.total_iterations_used} iters)")

        elif not timed_out and condition == "A":
            # Condition A: legacy linear loop (no tiered refinement)
            winner_result = await self._run_legacy_loop(
                coding_agent=coding_agent,
                competition_id=competition_id,
                c1_output=c1_output,
                skills_text=skills_text,
                current_code=best_code,
                max_iterations=max_iterations,
                time_remaining_fn=_time_remaining,
            )
            best_score = winner_result.best_score
            best_code = winner_result.best_code
            submission_path = winner_result.submission_path
            all_history = winner_result.experiment_history

        elif not timed_out and condition == "B":
            # Condition B: prototype only — run one full-fidelity pass, no refinement
            spec = ExperimentSpec(
                experiment_id=f"{competition_id}_full",
                description="Full-fidelity run of committed pipeline (condition B, no refinement)",
                change_specification="Execute committed pipeline at full fidelity",
                current_code=best_code,
                competition_id=competition_id,
                cv_strategy=c1_output.cv_strategy,
                retry_config=RetryConfig(max_attempts=3),
            )
            result = await coding_agent.execute_experiment_with_retry(spec)
            if result.cv_score is not None:
                best_score = result.cv_score
            all_history = [{"iteration": 0, "tier": 0, "description": "Full-fidelity (B)", "score": best_score, "delta": 0, "status": "baseline"}]

        # ── 5. Runner-up refinement (conditions D, E) ──────────────────
        usage_tracker.set_phase("runner_refine")
        if not timed_out:
            timed_out = _over_time("runner-up refinement")
        if not timed_out and use_runner_up and proto_output and proto_output.runner_up_model and proto_output.runner_up_model_code:
            if condition == "E":
                runner_budget = self._compute_winner_budget(max_iterations)  # same as winner
            else:
                runner_budget = self._compute_runner_budget(
                    max_iterations,
                    winner_result.total_iterations_used if winner_result else 0,
                )

            if runner_budget > 0:
                print(f"\n[{self.domain}] Phase: Runner-up Refinement (budget={runner_budget})")
                try:
                    runner_result = await self._run_runner_up(
                        proto_output=proto_output,
                        budget=runner_budget,
                        coding_agent=coding_agent,
                        refiner=None,
                        competition_id=competition_id,
                        cv_strategy=c1_output.cv_strategy,
                        c1_output=c1_output,
                        metric_dir=metric_dir,
                        skills_text=skills_text,
                        time_remaining_fn=_time_remaining,
                    )
                    runner_up_score = runner_result.best_score
                    print(f"[{self.domain}] Runner-up score: {runner_up_score:.4f}")
                except Exception as e:
                    print(f"[{self.domain}] Runner-up refinement failed: {e}")
                    import traceback
                    traceback.print_exc()

        # ── 6. Ensemble top-3 across both loops ─────────────────────────
        ensemble_method = "single_best"
        ensembled = None

        all_candidates: list[dict] = []
        if winner_result and getattr(winner_result, "kept_checkpoints", None):
            all_candidates.extend(winner_result.kept_checkpoints)
        if runner_result and getattr(runner_result, "kept_checkpoints", None):
            all_candidates.extend(runner_result.kept_checkpoints)

        viable = [
            c for c in all_candidates
            if c.get("submission_path") and c.get("oof_path")
        ]
        viable.sort(key=lambda c: c["score"], reverse=(metric_dir == "maximize"))
        top_checkpoints = viable[:3]

        # Fallback: if no kept_checkpoints were tracked, use final winner/runner paths
        if not top_checkpoints:
            if winner_result and winner_result.submission_path:
                top_checkpoints.append({
                    "score": winner_result.best_score,
                    "submission_path": winner_result.submission_path,
                    "oof_path": winner_result.oof_path,
                    "experiment_id": "winner",
                })
            if runner_result and runner_result.submission_path:
                top_checkpoints.append({
                    "score": runner_result.best_score,
                    "submission_path": runner_result.submission_path,
                    "oof_path": runner_result.oof_path,
                    "experiment_id": "runner_up",
                })

        used_ensemble = False
        if not timed_out:
            timed_out = _over_time("ensemble")
        if not timed_out and len(top_checkpoints) >= 2:
            ensembled = await self._ensemble_checkpoints(
                top_checkpoints, metric_dir, competition_id,
                coding_agent=coding_agent, c1_output=c1_output,
            )
            if ensembled:
                ens_sub, ens_oof, ens_method, ensemble_score = ensembled
                is_minimize = metric_dir == "minimize"
                ensemble_better = (
                    ensemble_score is not None
                    and ((ensemble_score < best_score) if is_minimize else (ensemble_score > best_score))
                )
                if ensemble_better:
                    submission_path = ens_sub
                    oof_path = ens_oof
                    ensemble_method = ens_method
                    used_ensemble = True
                    print(f"[{self.domain}] Ensemble ACCEPTED: {ens_method} score={ensemble_score:.4f} vs best={best_score:.4f}")
                    best_score = ensemble_score
                else:
                    print(f"[{self.domain}] Ensemble REJECTED: score={ensemble_score} vs best={best_score} — keeping best single member")

        # Pick the overall best between winner and runner-up
        if runner_up_score is not None:
            is_minimize = metric_dir == "minimize"
            runner_better = (runner_up_score < best_score) if is_minimize else (runner_up_score > best_score)
            if runner_better:
                best_score = runner_up_score
                best_code = runner_result.best_code
                if runner_result.submission_path and not used_ensemble:
                    submission_path = runner_result.submission_path
                    oof_path = runner_result.oof_path

        # ── 7. Produce learnings ───────────────────────────────────────
        usage_tracker.set_phase("learnings")
        if runner_result:
            all_history.extend(runner_result.experiment_history)

        if not skip_learnings:
            learnings = await self._produce_learnings(
                competition_id, c1_output, all_history
            )
            print(f"[{self.domain}] Produced {len(learnings)} learnings")

            for meta, body in learnings:
                self.skill_store.save_learning(
                    "competition", self.domain, competition_id, meta, body
                )
        else:
            learnings = []
            print(f"[{self.domain}] Learnings skipped (ablation mode)")

        # Phase 0 instrumentation: record whether refinement beat Phase 0
        if use_prototyping and prototype_log:
            p0_winner = next(
                (e["score"] for e in prototype_log
                 if e.get("phase") == "phase0" and e.get("score") is not None),
                None,
            )
            if p0_winner is not None:
                refinement_beat = (
                    (best_score < p0_winner) if metric_dir == "minimize"
                    else (best_score > p0_winner)
                )
                gain = best_score - p0_winner
            else:
                refinement_beat = None
                gain = None
            prototype_log.append({
                "phase": "phase0_summary",
                "phase0_winner_score": p0_winner,
                "winner_final_score": winner_result.best_score if winner_result else None,
                "runner_up_final_score": runner_up_score,
                "refinement_beat_phase_0": refinement_beat,
                "gain_over_phase_0": gain,
            })

        # Save logs
        self.skill_store.save_experiment_log(competition_id, all_history)
        if prototype_log:
            self._save_prototype_log(competition_id, prototype_log)
        if all_history:
            self._save_refinement_log(competition_id, all_history, tier_summaries)

        total_time = (time.time() - start_time) / 3600
        print(f"\n[{self.domain}] Complete: {total_time:.1f}h (condition={condition})")
        print(f"[{self.domain}] Best score: {best_score:.4f} (baseline: {baseline_score:.4f})")

        return DomainAgentResult(
            competition_id=competition_id,
            domain=self.domain,
            best_cv_score=best_score,
            best_cv_std=0.0,
            baseline_score=baseline_score,
            experiment_history=all_history,
            learnings=learnings,
            submission_path=submission_path,
            oof_predictions_path=oof_path,
            total_iterations=sum([
                winner_result.total_iterations_used if winner_result else 0,
                runner_result.total_iterations_used if runner_result else 0,
            ]),
            best_checkpoints=top_checkpoints,
            ensemble_method=ensemble_method,
            prototype_log=prototype_log,
            refinement_log=all_history,
            runner_up_score=runner_up_score,
        )

    # ── Condition A: legacy linear loop ───────────────────────────

    async def _run_legacy_loop(
        self,
        coding_agent: CodingAgent,
        competition_id: str,
        c1_output: C1Output,
        skills_text: str,
        current_code: str,
        max_iterations: int,
        time_remaining_fn=None,
    ) -> RefinementResult:
        """
        Condition A: old blind linear loop (no prototyping, no tiers).

        LLM proposes one change → C4 executes → stagnation check.
        Kept for ablation comparison against the new system.
        """
        TIME_RESERVE_SECS = 300  # stop iterating with 5 min left for cleanup
        STAGNATION_LIMIT = 3
        metric_dir = c1_output.competition_meta.metric_direction
        is_minimize = metric_dir == "minimize"
        best_score = float("inf") if is_minimize else float("-inf")
        best_code = current_code
        best_submission_path = None
        best_oof_path = None
        history = []
        consecutive_no_improve = 0

        for iteration in range(1, max_iterations + 1):
            if time_remaining_fn and time_remaining_fn() < TIME_RESERVE_SECS:
                print(f"[{self.domain}] Time running low ({time_remaining_fn():.0f}s left) — stopping legacy loop")
                break
            print(f"[{self.domain}] Legacy iter {iteration}/{max_iterations} (best={best_score})")

            # LLM proposes
            plan, change_spec = await self._propose_next_legacy(
                skills_text, history, current_code, best_score, c1_output
            )

            # Execute via C4
            spec = ExperimentSpec(
                experiment_id=f"{competition_id}_legacy_{iteration}",
                description=plan[:200],
                change_specification=change_spec,
                current_code=current_code,
                competition_id=competition_id,
                cv_strategy=c1_output.cv_strategy,
                retry_config=RetryConfig(max_attempts=3, max_time_per_attempt=1800),
            )

            try:
                result = await coding_agent.execute_experiment_with_retry(spec)
            except Exception as e:
                import traceback
                print(f"[{self.domain}] Legacy iter {iteration} raised: {type(e).__name__}: {e}")
                traceback.print_exc()
                history.append({"iteration": iteration, "description": plan, "score": None, "delta": 0, "status": "error"})
                consecutive_no_improve += 1
                if consecutive_no_improve >= STAGNATION_LIMIT:
                    break
                continue

            if result.status.value == "success" and result.cv_score is not None:
                score = result.cv_score
                improved = (score < best_score) if is_minimize else (score > best_score)
                delta = score - best_score if best_score not in (float("inf"), float("-inf")) else 0.0

                if improved:
                    best_score = score
                    best_code = result.modified_code or current_code
                    current_code = best_code
                    exp_dir = self.workspace_dir / spec.experiment_id / "output"
                    sub = exp_dir / "submission.csv"
                    oof = exp_dir / "oof_predictions.csv"
                    if sub.exists():
                        best_submission_path = sub
                    if oof.exists():
                        best_oof_path = oof
                    consecutive_no_improve = 0
                else:
                    current_code = best_code  # explicit revert
                    consecutive_no_improve += 1

                history.append({
                    "iteration": iteration, "description": plan,
                    "score": score, "delta": delta,
                    "status": "kept" if improved else "reverted",
                })
            else:
                history.append({"iteration": iteration, "description": plan, "score": None, "delta": 0, "status": "failed"})
                consecutive_no_improve += 1

            if consecutive_no_improve >= STAGNATION_LIMIT:
                print(f"[{self.domain}] Stagnation limit reached")
                break

        return RefinementResult(
            best_score=best_score,
            best_code=best_code,
            experiment_history=history,
            submission_path=best_submission_path,
            oof_path=best_oof_path,
            total_iterations_used=len(history),
        )

    def _format_history(self, history: list, recent_n: int = 5) -> str:
        """
        Tiered history format: compact summary of older iters + full detail for recent.

        - Iters older than `recent_n` become a structured summary block:
          score trajectory, kept directions, reverted directions.
        - Last `recent_n` iters are listed verbatim.
        - Fits ~10–20 lines even for 50+ iterations.
        """
        if not history:
            return "(first iteration)"

        def line(exp) -> str:
            score_str = f"{exp['score']:.4f}" if exp.get("score") is not None else "FAILED"
            return f"- Iter {exp['iteration']}: {exp['description'][:80]} → {score_str} [{exp['status']}]"

        if len(history) <= recent_n:
            return "\n".join(line(e) for e in history)

        old, recent = history[:-recent_n], history[-recent_n:]
        kept = [e for e in old if e.get("status") == "kept"]
        reverted = [e for e in old if e.get("status") == "reverted"]
        failed = [e for e in old if e.get("status") in ("failed", "error")]

        def short(e) -> str:
            s = f"{e['score']:.4f}" if e.get("score") is not None else "—"
            return f"  · Iter {e['iteration']}: {e['description'][:70]} ({s})"

        scores = [e.get("score") for e in history if e.get("score") is not None]
        traj = ""
        if scores:
            traj = f"Score trajectory: {scores[0]:.4f} → {max(scores) if len(scores) > 1 else scores[0]:.4f} (best), "
            traj += f"{len(kept)} kept / {len(reverted)} reverted / {len(failed)} failed over {len(old)} older iters.\n"

        parts = [f"[Summary of older {len(old)} iterations]"]
        if traj:
            parts.append(traj.rstrip())
        if kept:
            parts.append("Kept (in current code):")
            parts.extend(short(e) for e in kept[-8:])
        if reverted:
            parts.append("Reverted (didn't help — don't re-propose):")
            parts.extend(short(e) for e in reverted[-8:])
        parts.append("")
        parts.append(f"[Recent {len(recent)} iterations in full]")
        parts.extend(line(e) for e in recent)
        return "\n".join(parts)

    async def _propose_next_legacy(
        self, skills_text, history, current_code, current_score, c1_output
    ) -> tuple[str, str]:
        """Legacy proposal: LLM proposes one change (condition A only)."""
        history_text = self._format_history(history)

        prompt = f"""You are an ML engineer working on a Kaggle competition.

Competition: {c1_output.competition_meta.competition_id}
Metric: {c1_output.competition_meta.metric} ({c1_output.competition_meta.metric_direction})
Data: {c1_output.task_profile.rows} rows, {c1_output.task_profile.features} features
Current score: {current_score}

History:
{history_text}

{f"Skills: {skills_text[:2000]}" if skills_text else ""}

Code (first 3000 chars):
{current_code[:3000]}

Propose ONE atomic change to improve the score.
Return JSON: {{"plan": "description", "change_specification": "detailed instructions"}}
"""
        text = await call_llm(prompt)
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                data = json.loads(text[start:end])
                return data["plan"], data["change_specification"]
        except (json.JSONDecodeError, KeyError):
            pass
        return text[:200], text

    # ── Enhanced loop (legacy loop + soft tier guidance) ────────────────

    async def _run_enhanced_loop(
        self,
        coding_agent: CodingAgent,
        competition_id: str,
        c1_output: C1Output,
        skills_text: str,
        current_code: str,
        max_iterations: int,
        initial_score: float = 0.0,
        time_remaining_fn=None,
    ) -> RefinementResult:
        """
        Enhanced loop: same simple structure as _run_legacy_loop
        but with soft tier guidance and explicit revert-on-regress.
        """
        TIME_RESERVE_SECS = 300  # stop iterating with 5 min left for cleanup
        TIER_STAGNATION = 2     # auto-escalate tier after 2 consecutive no-improvements
        metric_dir = c1_output.competition_meta.metric_direction
        is_minimize = metric_dir == "minimize"
        best_score = float("inf") if is_minimize else float("-inf")
        best_code = current_code
        best_submission_path = None
        best_oof_path = None
        history = []
        kept_checkpoints: list[dict] = []
        consecutive_no_improve = 0

        # Lightweight tier tracking
        tier = {"current": 1}

        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            if time_remaining_fn and time_remaining_fn() < TIME_RESERVE_SECS:
                print(f"[{self.domain}] Time running low ({time_remaining_fn():.0f}s left) — stopping enhanced loop")
                break
            tier_labels = {1: "Exploring", 2: "Optimizing", 3: "Fine-tuning"}
            tier_label = tier_labels.get(tier["current"], "Exploring")
            print(f"[{self.domain}] Iter {iteration}/{max_iterations} [{tier_label}] (best={best_score})")

            # LLM proposes with tier context
            plan, change_spec, decision = await self._propose_next_with_tiers(
                skills_text, history, current_code, best_score, c1_output, tier
            )

            # Handle LLM decisions
            if decision == "STOP":
                print(f"[{self.domain}] LLM decided to STOP at iter {iteration}")
                break
            if decision == "NEXT_TIER" and tier["current"] < 3:
                tier["current"] += 1
                consecutive_no_improve = 0
                print(f"[{self.domain}] LLM advanced to Tier {tier['current']}")
                iteration -= 1  # don't consume an iteration for tier change
                continue

            # Execute via C4
            spec = ExperimentSpec(
                experiment_id=f"{competition_id}_t{tier['current']}_i{iteration}",
                description=plan[:200],
                change_specification=change_spec,
                current_code=current_code,
                competition_id=competition_id,
                cv_strategy=c1_output.cv_strategy,
                retry_config=RetryConfig(max_attempts=3, max_time_per_attempt=1800),
            )

            try:
                result = await coding_agent.execute_experiment_with_retry(spec)
            except Exception as e:
                history.append({"iteration": iteration, "tier": tier["current"], "description": plan, "score": None, "delta": 0, "status": "error"})
                consecutive_no_improve += 1
                if consecutive_no_improve >= TIER_STAGNATION:
                    if tier["current"] < 3:
                        tier["current"] += 1
                        consecutive_no_improve = 0
                        print(f"[{self.domain}] Stagnation → auto-escalated to Tier {tier['current']}")
                    else:
                        print(f"[{self.domain}] Stagnation at Tier 3 — stopping")
                        break
                continue

            if result.status.value == "success" and result.cv_score is not None:
                score = result.cv_score
                improved = (score < best_score) if is_minimize else (score > best_score)
                delta = score - best_score if best_score not in (float("inf"), float("-inf")) else 0.0
                dir_label = "lower is better" if is_minimize else "higher is better"

                if improved:
                    best_score = score
                    best_code = result.modified_code or current_code
                    current_code = best_code
                    # Track submission/oof from experiment workspace
                    exp_dir = self.workspace_dir / spec.experiment_id / "output"
                    sub = exp_dir / "submission.csv"
                    oof = exp_dir / "oof_predictions.csv"
                    if sub.exists():
                        best_submission_path = sub
                    if oof.exists():
                        best_oof_path = oof
                    kept_checkpoints.append({
                        "score": score,
                        "submission_path": sub if sub.exists() else None,
                        "oof_path": oof if oof.exists() else None,
                        "experiment_id": spec.experiment_id,
                    })
                    consecutive_no_improve = 0
                    print(f"    KEPT: {score:.4f} (delta={delta:+.4f}, {dir_label})")
                else:
                    # REVERT — always use best code for next proposal
                    current_code = best_code
                    consecutive_no_improve += 1
                    print(f"    REVERTED: {score:.4f} (delta={delta:+.4f}, {dir_label})")

                history.append({
                    "iteration": iteration, "tier": tier["current"],
                    "description": plan, "score": score, "delta": delta,
                    "status": "kept" if improved else "reverted",
                })
            else:
                history.append({"iteration": iteration, "tier": tier["current"], "description": plan, "score": None, "delta": 0, "status": "failed"})
                consecutive_no_improve += 1

            # Auto-escalate tier on stagnation instead of stopping
            if consecutive_no_improve >= TIER_STAGNATION:
                if tier["current"] < 3:
                    tier["current"] += 1
                    consecutive_no_improve = 0
                    print(f"[{self.domain}] Stagnation → auto-escalated to Tier {tier['current']}")
                else:
                    print(f"[{self.domain}] Stagnation at Tier 3 — stopping")
                    break

        return RefinementResult(
            best_score=best_score,
            best_code=best_code,
            experiment_history=history,
            submission_path=best_submission_path,
            oof_path=best_oof_path,
            total_iterations_used=len(history),
            kept_checkpoints=kept_checkpoints,
        )

    async def _propose_next_with_tiers(
        self, skills_text, history, current_code, current_score, c1_output, tier_state
    ) -> tuple[str, str, str]:
        """Enhanced proposal: same simplicity + soft tier guidance."""
        history_text = self._format_history(history)
        from haste.resource_probe import format_budget as _fmt
        from haste.resource_probe import probe as _probe
        budget_text = _fmt(_probe())

        # Tier guidance (short, not prescriptive)
        tier_guidance = {
            1: "Exploring — try fundamentally different approaches, big changes welcome.",
            2: "Optimizing — tune what's working, refine the winning approach.",
            3: "Fine-tuning — smaller, finer-grained changes when bigger tweaks have plateaued. Continue until a change no longer yields improvement.",
        }
        tier_label = {1: "Explore", 2: "Optimize", 3: "Fine-tune"}

        prompt = f"""You are an ML engineer working on a Kaggle competition.

Competition: {c1_output.competition_meta.competition_id}
Metric: {c1_output.competition_meta.metric} ({c1_output.competition_meta.metric_direction})
Data: {c1_output.task_profile.rows} rows, {c1_output.task_profile.features} features
Current best score: {current_score}

Phase: {tier_label.get(tier_state['current'], 'Explore')}
{tier_guidance.get(tier_state['current'], tier_guidance[1])}

{budget_text}

History:
{history_text}

{f"Skills: {skills_text[:2000]}" if skills_text else ""}

Code (first 3000 chars):
{current_code[:3000]}

## Failure Mode Diagnosis
First, diagnose which failure mode best describes the current state:
1. UNDERFITTING — train score close to baseline, small train-val gap → increase capacity or add features
2. OVERFITTING — large train-val gap, high train score → add regularization, reduce features, simplify
3. FEATURE_GAP — top features dominate, score plateaus despite model changes → engineer features from new angles
4. NOISE_CEILING — high CV variance, score fluctuates between runs → robust models, noise handling
5. DISTRIBUTION_MISMATCH — consistent train-val-test disagreement → adapt preprocessing, check for drift
6. DIMINISHING_RETURNS — each iteration improves <0.1% → consider switching approach entirely

Mention which mode applies and which past learning (if any) influenced your decision.

Propose ONE atomic change to improve the score.
Return JSON: {{"plan": "description", "change_specification": "detailed instructions", "decision": "CONTINUE"}}
Use "decision": "NEXT_TIER" if this phase feels exhausted. Use "STOP" only when you're confident no remaining change will yield further improvement.
"""
        text = await call_llm(prompt)
        decision = "CONTINUE"
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                data = json.loads(text[start:end])
                decision = data.get("decision", "CONTINUE").upper()
                if decision not in ("CONTINUE", "NEXT_TIER", "STOP"):
                    decision = "CONTINUE"
                return data.get("plan", text[:200]), data.get("change_specification", text), decision
        except (json.JSONDecodeError, KeyError):
            pass
        return text[:200], text, decision

    # ── Phase 0: Quick model selection ──────────────────────────────

    async def _run_phase0(
        self,
        coding_agent: CodingAgent,
        competition_id: str,
        c1_output: C1Output,
        skills_text: str,
        template_code: str,
        has_gpu: bool = True,
        time_remaining_fn=None,
    ) -> dict:
        """
        Phase 0: Test 3 diverse model approaches on full data with 1-fold validation.

        Returns dict with best_code, best_score, runner_up_code, runner_up_name, log.
        Unlike the old 5-stage prototyping, this:
        - Runs on FULL data (not 25% subsample)
        - Uses 1-fold validation (fast but representative)
        - Tests only model family (no CP2-CP5)
        - Does NOT lock anything — winner is just a starting point
        """
        metric_dir = c1_output.competition_meta.metric_direction
        is_minimize = metric_dir == "minimize"

        from haste.resource_probe import format_budget as _fmt
        from haste.resource_probe import probe as _probe
        budget_text = _fmt(_probe())

        # Ask LLM to propose 3 diverse model approaches
        prompt = f"""You are an ML engineer starting a Kaggle competition.

Competition: {c1_output.competition_meta.competition_id}
Domain: {self.domain}
Metric: {c1_output.competition_meta.metric} ({metric_dir})
Data: {c1_output.task_profile.rows} rows, {c1_output.task_profile.features} features
Target: {c1_output.task_profile.target_type}
Numerical features: {c1_output.task_profile.numerical}
Categorical features: {c1_output.task_profile.categorical}
Missing rate: {c1_output.task_profile.missing_rate}

{budget_text}

Phase 0 is a diversity screen across model families — the winner will be refined later.

Context (not restrictions):
- The resources above are accurate — a GPU is typically present on the compute node. Plan to use it.
- For image tasks, dataloader throughput scales with CPU cores (JPEG decode + augment are CPU work);
  per-step GPU compute scales with model size, resolution, and batch size; VRAM scales with
  model × batch × resolution. Factor these against the resources above.
- Aim as high as the resources support. Don't default to small models if the budget allows more.

{f"Skills from past competitions: {skills_text[:2000]}" if skills_text else ""}

Propose 3 DIVERSE model approaches to try. Each should be a fundamentally different strategy.
For example: gradient boosting vs neural net vs linear model, or different preprocessing philosophies.

Return JSON:
```json
{{
    "models": [
        {{"name": "Short name", "description": "What to try and why", "change_specification": "Detailed code changes to implement this approach"}},
        {{"name": "Short name", "description": "What to try and why", "change_specification": "Detailed code changes to implement this approach"}},
        {{"name": "Short name", "description": "What to try and why", "change_specification": "Detailed code changes to implement this approach"}}
    ]
}}
```
"""
        text = await call_llm(prompt)

        # Parse proposals
        models = []
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                data = json.loads(text[start:end])
                models = data.get("models", [])
        except (json.JSONDecodeError, KeyError):
            pass

        if not models:
            print(f"[{self.domain}] Phase 0: LLM didn't return valid models, using template as-is")
            return {"best_code": template_code, "best_score": 0.0, "log": []}

        # Use 1-fold quick validation for Phase 0
        from haste.coding_agent.schemas import CVStrategy
        quick_cv = CVStrategy(
            strategy_type="SimpleValidation",
            n_splits=1,
            test_size=0.25,
            random_state=42,
        )

        # Run each model
        TIME_RESERVE_SECS = 300
        results = []
        log = []
        for i, model in enumerate(models[:3]):
            if time_remaining_fn and time_remaining_fn() < TIME_RESERVE_SECS:
                print(f"[{self.domain}] Time running low ({time_remaining_fn():.0f}s left) — stopping Phase 0 early")
                break
            name = model.get("name", f"model_{i}")
            print(f"[{self.domain}] Phase 0 [{i+1}/3]: {name}")

            spec = ExperimentSpec(
                experiment_id=f"{competition_id}_phase0_{i}",
                description=f"Phase 0: {model.get('description', name)[:200]}",
                change_specification=model.get("change_specification", ""),
                current_code=template_code,
                competition_id=competition_id,
                cv_strategy=quick_cv,
                retry_config=RetryConfig(max_attempts=2, max_time_per_attempt=900),
            )

            try:
                result = await coding_agent.execute_experiment_with_retry(spec)
                score = result.cv_score if result.cv_score is not None else (float("inf") if is_minimize else float("-inf"))
                code = result.modified_code or template_code
                results.append({"name": name, "score": score, "code": code})
                log.append({"phase": "phase0", "model": name, "score": score, "status": result.status.value})
                print(f"  → {name}: {score:.4f}")
            except Exception as e:
                print(f"  → {name}: FAILED ({e})")
                log.append({"phase": "phase0", "model": name, "score": None, "status": "error"})

        if not results:
            return {"best_code": template_code, "best_score": 0.0, "log": log}

        # Sort by score (best first)
        results.sort(key=lambda r: r["score"], reverse=not is_minimize)

        best = results[0]
        runner_up = results[1] if len(results) > 1 else None

        return {
            "best_code": best["code"],
            "best_score": best["score"],
            "best_name": best["name"],
            "runner_up_code": runner_up["code"] if runner_up else None,
            "runner_up_name": runner_up["name"] if runner_up else None,
            "baseline_score": results[-1]["score"] if results else 0.0,
            "log": log,
        }

    # ── Budget computation ────────────────────────────────────────────

    def _compute_winner_budget(self, max_iterations: int) -> int:
        """Winner budget: min(15, total - 8) to leave room for runner-up."""
        return min(self.DEFAULT_WINNER_BUDGET, max(1, max_iterations - self.DEFAULT_RUNNER_BUDGET))

    def _compute_runner_budget(self, max_iterations: int, winner_used: int) -> int:
        """Runner-up budget: min(8, remaining after winner)."""
        remaining = max_iterations - winner_used
        return min(self.DEFAULT_RUNNER_BUDGET, max(0, remaining))

    # ── Runner-up phase ───────────────────────────────────────────────

    async def _run_runner_up(
        self,
        proto_output,
        budget: int,
        coding_agent: CodingAgent,
        refiner,  # unused now, kept for signature compatibility
        competition_id: str,
        cv_strategy,
        c1_output: C1Output,
        metric_dir: str,
        skills_text: str,
        time_remaining_fn=None,
    ) -> RefinementResult:
        """
        Run the runner-up model through the enhanced loop.

        Takes the 2nd-place model from Phase 0 and refines with a shorter budget.
        """
        runner_code = proto_output.runner_up_model_code
        if not runner_code:
            runner_code = proto_output.committed_pipeline_code

        return await self._run_enhanced_loop(
            coding_agent=coding_agent,
            competition_id=f"{competition_id}_runner",
            c1_output=c1_output,
            skills_text=skills_text,
            current_code=runner_code,
            max_iterations=budget,
            initial_score=proto_output.best_prototype_score,
            time_remaining_fn=time_remaining_fn,
        )

    # ── Ensemble ──────────────────────────────────────────────────────

    async def _ensemble_checkpoints(
        self,
        checkpoints: list[dict],
        metric_dir: str,
        competition_id: str,
        coding_agent: CodingAgent,
        c1_output: C1Output,
    ) -> Optional[tuple[Path, Path, str, Optional[float]]]:
        """
        Ensemble top-N checkpoints via C4 — the coding agent writes a script that
        rank-averages member OOFs/submissions and scores the ensemble OOF against
        ground truth using the same competition metric refinement experiments use.

        Returns (submission_path, oof_path, method, ensemble_score) or None.
        """
        valid = [
            c for c in checkpoints
            if c.get("submission_path") and Path(c["submission_path"]).exists()
            and c.get("oof_path") and Path(c["oof_path"]).exists()
        ]
        if len(valid) < 2:
            return None

        member_lines = "\n".join(
            f"  - member {i}: submission={c['submission_path']}, oof={c['oof_path']}, "
            f"member_score={c.get('score')}"
            for i, c in enumerate(valid)
        )
        metric = c1_output.competition_meta.metric

        spec = ExperimentSpec(
            experiment_id=f"{competition_id}_ensemble",
            description=f"Rank-average ensemble of {len(valid)} members, scored on {metric}",
            change_specification=(
                f"Write a standalone script that builds a rank-averaged ensemble over "
                f"these {len(valid)} member checkpoints and scores it the same way "
                f"the refinement experiments score themselves.\n\n"
                f"Members:\n{member_lines}\n\n"
                f"Steps:\n"
                f"1. Load each member's submission.csv and rank-average (pct=True) the "
                f"prediction columns across members. Preserve the id column. Write the "
                f"ensembled submission to output/submission.csv in the same format as "
                f"the member submissions.\n"
                f"2. Load each member's oof_predictions.csv and rank-average the "
                f"prediction column across members. Write output/oof_predictions.csv.\n"
                f"3. Load ground-truth labels from the competition data in data/ "
                f"(same target-column convention the training scripts use).\n"
                f"4. Align the ensembled OOF to truth and compute the competition "
                f"metric '{metric}' ({metric_dir}) using the exact same sklearn formula "
                f"the member training scripts use for this metric. This is the "
                f"ensemble's cv_score.\n"
                f"5. Write output/results.json: {{'status': 'success', "
                f"'cv_score': <float>, 'cv_std': 0.0, 'execution_time': <float>}}.\n\n"
                f"If ensembling is infeasible (mismatched row counts, missing columns, "
                f"unscorable metric), exit non-zero so this is skipped — never silently "
                f"fall back to a single member."
            ),
            current_code="# ensemble script — to be written by the coding agent\n",
            competition_id=competition_id,
            cv_strategy=c1_output.cv_strategy,
            retry_config=RetryConfig(max_attempts=3, max_time_per_attempt=1800),
        )

        try:
            result = await coding_agent.execute_experiment_with_retry(spec)
        except Exception as e:
            print(f"[{self.domain}] Ensemble C4 run failed: {e}")
            return None

        if result.status.value != "success" or result.cv_score is None:
            print(f"[{self.domain}] Ensemble C4 did not produce a score; skipping ensemble")
            return None

        exp_dir = self.workspace_dir / spec.experiment_id / "output"
        sub_path = exp_dir / "submission.csv"
        oof_path = exp_dir / "oof_predictions.csv"
        if not sub_path.exists() or not oof_path.exists():
            print(f"[{self.domain}] Ensemble C4 missing artifacts at {exp_dir}; skipping")
            return None

        n = len(valid)
        return sub_path, oof_path, f"rank_average_{n}", float(result.cv_score)

    # ── Skill extraction helpers ──────────────────────────────────────

    def _extract_refinement_hints(self, skills_text: str) -> str:
        """Extract refinement hint sections from loaded skills."""
        if not skills_text:
            return ""

        # Look for refinement_hint type skills in the text
        lines = skills_text.split("\n")
        hint_lines = []
        in_hint = False
        for line in lines:
            if "refinement_hint" in line.lower() or "micro-tuning" in line.lower():
                in_hint = True
            elif line.startswith("---") or line.startswith("# "):
                if in_hint and hint_lines:
                    hint_lines.append("")  # separator
                in_hint = False
            if in_hint:
                hint_lines.append(line)

        return "\n".join(hint_lines)

    # ── Log saving ────────────────────────────────────────────────────

    def _save_prototype_log(self, competition_id: str, prototype_log: list[dict]):
        """Save prototype results for skill extraction."""
        log_dir = self.skill_store.root / "competition" / competition_id
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / "prototype_log.json"
        log_path.write_text(json.dumps(prototype_log, indent=2, default=str))

    def _save_refinement_log(
        self,
        competition_id: str,
        history: list[dict],
        tier_summaries: list[str],
    ):
        """Save refinement history with tier summaries for skill extraction."""
        log_dir = self.skill_store.root / "competition" / competition_id
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / "refinement_log.json"
        log_data = {
            "history": history,
            "tier_summaries": tier_summaries,
        }
        log_path.write_text(json.dumps(log_data, indent=2, default=str))

    # ── Learning production ───────────────────────────────────────────

    async def _produce_learnings(
        self,
        competition_id: str,
        c1_output: C1Output,
        experiment_history: list[dict],
    ) -> list[tuple[SkillMetadata, str]]:
        """
        LLM reflects on experiment history and produces plain-text learnings.

        Each learning includes a proposed tier (competition, domain, or global).
        The meta-agent validates and promotes.
        """
        if not experiment_history:
            return []

        # Build experiment summary
        exp_summary = ""
        for exp in experiment_history:
            score_str = f"{exp['score']:.4f}" if exp.get("score") is not None else "FAILED"
            delta_str = f"(delta={exp['delta']:+.4f})" if exp.get("delta") is not None else ""
            status = exp.get("status", "?")
            tier_label = f"[Tier {exp.get('tier', '?')}]" if exp.get("tier") else ""
            exp_summary += f"- {tier_label} {exp.get('description', exp.get('technique', ''))[:80]} → {score_str} {delta_str} [{status}]\n"

        prompt = f"""You just finished working on the Kaggle competition "{competition_id}".
Domain: {self.domain}
Task type: {c1_output.task_profile.target_type}
Metric: {c1_output.competition_meta.metric} ({c1_output.competition_meta.metric_direction})
Dataset: {c1_output.task_profile.rows} rows, {c1_output.task_profile.features} features

## Your Experiments and Results
{exp_summary}

## Task
Write a set of learnings — things you discovered that could help in future competitions.

Important: Distinguish between SUCCESS and FAILURE learnings:
- **What worked** — "this technique improved the score because..." with evidence
- **What failed** — "this technique hurt the score because..." with conditions
  Failure learnings are equally valuable. Knowing what NOT to do saves future compute.

For failure learnings, note:
- WHY it failed (overfitting? wrong model family? bad feature engineering?)
- WHEN it might fail again (conditions to watch for in future competitions)

For each learning:
- Describe the technique or insight in plain language
- Note when/where it applies (and when it doesn't)
- Reference which experiments support it and the score changes

Also classify each learning:
- "competition" — specific to this competition only (can't be reused)
- "domain" — relevant to similar {self.domain} tasks
- "global" — relevant to any ML task (universally useful)

Respond with EXACTLY this JSON:
```json
{{
    "learnings": [
        {{
            "title": "Short title of the learning",
            "body": "Full description with evidence",
            "proposed_tier": "competition|domain|global"
        }}
    ]
}}
```

Write 2-5 learnings. Focus on actionable, non-obvious insights.
Do NOT include obvious things like "try different models" or "do feature engineering".
"""

        text = await call_llm(prompt)

        learnings = []
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                data = json.loads(text[start:end])
                for i, learning in enumerate(data.get("learnings", []), 1):
                    tier = learning.get("proposed_tier", "competition")
                    prefix = {
                        "global": "GLOBAL",
                        "domain": self.domain.upper()[:3],
                        "competition": "COMP",
                    }.get(tier, "COMP")

                    meta = SkillMetadata(
                        name=f"{prefix}-{competition_id[:8]}-{i:03d}",
                        domain=self.domain if tier != "global" else "global",
                        type="technique",
                        evidence_count=1,
                        source_competitions=[competition_id],
                        status="candidate",
                        created=str(date.today()),
                    )
                    title = learning.get("title", "Untitled")
                    body = f"# {title}\n\n{learning.get('body', '')}"
                    learnings.append((meta, body))
        except (json.JSONDecodeError, KeyError) as e:
            print(f"[{self.domain}] Error parsing learnings: {e}")

        return learnings
