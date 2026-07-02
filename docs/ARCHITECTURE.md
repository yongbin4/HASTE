# HASTE Architecture

This document maps the paper's system description onto the code. Read it top-down: each layer delegates to the one below.

## Execution flow

`run_mlebench.py` parses CLI flags, points the mle-bench registry at the data directory, and calls `MetaAgent.run_all()` with the competition list, condition, and budgets.

### MetaAgent — `haste/meta_agent.py`

The orchestrator. It:

1. Tags each competition with a domain (tabular / vision / nlp) via `haste/competition_tagger.py`.
2. Runs a `DomainAgent` per competition, passing only the skill tiers relevant to that domain.
3. Between competitions, promotes learnings up the hierarchy (competition → domain → global) via `haste/skills/extractor.py`.
4. Aggregates per-competition results into `mlebench_runs/<timestamp>/submission.jsonl` and recovers partial results if a competition crashes.

### DomainAgent — `haste/domain_agent.py`

The per-competition worker. For each competition it runs, in order:

1. **Competition understanding** (`haste/understanding/`) — parses MLE-bench metadata (`meta_parser.py`), profiles the task (`task_profiler.py`), picks a CV strategy (`cv_selector.py`), calibrates a baseline score (`baseline_calibrator.py`), and generates a starter template (`template_generator.py`). Its output is the contract consumed by the experiment loop.
2. **Phase 0 prototyping** *(conditions B, D, E)* — cheaply tries multiple candidate approaches at low fidelity and commits to the most promising.
3. **Tiered refinement** *(conditions C, D, E)* — promotes top candidates to higher-fidelity runs, iterating within the `--max-iterations` budget.
4. **Runner-up refinement** *(conditions D, E)* — spends part of the budget refining the second-best candidate; condition E always forces both top-2 candidates to full fidelity.
5. **Learning production** — distills what worked/failed into competition-tier skills (skipped with `--skip-learnings`).

Condition `A` bypasses 2–4 entirely and runs the legacy linear propose-one-change loop (the legacy baseline in the paper's ablation).

### Skill store — `haste/skills/store.py`, `haste/skills/schema.py`

Plain-text skills in a filesystem hierarchy rooted at `HASTE_SKILLS_DIR` (default `./skills`):

```
skills/
├── global/                  # loaded by ALL agents
├── domain/
│   ├── tabular/             # loaded by the matching domain agent
│   ├── vision/
│   └── nlp/
└── competition/
    └── <competition_id>/    # ephemeral, per-competition learnings
```

An agent loads `global + domain/<its domain> + competition/<current id>`. The `--flat-skills` flag disables scoping and loads everything into every agent — the flat-loading ablation from the paper. `haste/skills/extractor.py` performs LLM-driven abstraction to promote competition learnings into domain/global tiers.

### Coding agent — `haste/coding_agent/`

Executes code edits and experiments inside the competition workspace. `agent.py` is the interface consumed by the prototyping/refinement loops; `schemas.py` defines the `ExperimentSpec`/result contracts (pydantic). Backends are pluggable via `backends/`:

- **`cli_backend.py`** (default) — spawns `claude -p` as a subprocess with `stream-json` output. Detects rate-limit exits and retries with exponential backoff (up to 5 attempts), records token usage from result messages, and honors `HASTE_CLAUDE_EFFORT`.
- **`sdk_backend.py`** — uses the Claude Agent SDK (`claude-agent-sdk`, lazy-imported); requires `ANTHROPIC_API_KEY`.

### LLM plumbing — `haste/llm_client.py`, `haste/usage_tracker.py`

`llm_client.call_llm()` is the single choke point for coding-agent-external LLM calls (tagging, skill extraction, understanding steps). It shells out to `claude -p` with retries/backoff, and honors the `HASTE_CLAUDE_MODEL` / `HASTE_CLAUDE_EFFORT` pins. `usage_tracker.py` records token usage per call site. `haste/resource_probe.py` snapshots hardware (GPU/CPU/RAM) so experiment specs can be sized to the machine.

## mle-bench integration

The [openai/mle-bench](https://github.com/openai/mle-bench) repo is a pinned git submodule at `./mle-bench`, imported via `sys.path` insertion at three sites:

- `run_mlebench.py` — registry + competition listing
- `haste/understanding/pipeline.py` — competition metadata
- `haste/coding_agent/agent.py` — workspace/data paths

Data preparation (`mlebench prepare`) and grading (`mlebench grade`) run in a separate venv (see README) so the benchmark's heavy dependency set stays out of the agent environment, and so grading can pin `pandas<3.0`.

## Configuration

`haste/config.py` is the single configuration surface — every knob is an environment variable with a default (see the README table and `.env.example`). `run_mlebench.py` loads `.env` at startup via python-dotenv.

> **Naming note:** the `C1_*` / `C4_*` environment variables keep their historical component IDs (C1 = competition understanding, C4 = coding agent) so existing run configurations stay valid.
