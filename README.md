# HASTE: Hierarchical Accumulation of Skills for Transfer-Efficient ML Engineering

[![arXiv](https://img.shields.io/badge/arXiv-2606.30911-b31b1b.svg)](https://arxiv.org/abs/2606.30911)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

Code for the paper [**"Why Solve It Twice? Hierarchical Accumulation of Skills for Transfer-Efficient ML Engineering"**](https://arxiv.org/abs/2606.30911) (Kim, Talebirad, Zaïane — University of Alberta / Amii).

ML engineering agents waste compute rediscovering known techniques because every competition is a cold start. HASTE organizes cross-competition knowledge into three scope tiers — **global**, **domain**, and **competition-specific** — each coupled to a matching agent level. An orchestrator coordinates domain specialists and promotes learnings between tiers via LLM-driven abstraction.

**Headline results** (see the paper for full details):

- **77.3% medal rate (best run) on MLE-bench Lite** (22 Kaggle competitions) with Claude Sonnet 4.6 at 12 h per competition.
- Holding a 159-skill inventory constant across 8 competitions, **tiered loading achieves a 100% medal rate vs. 62.5% for flat loading** (the same rate as loading no skills at all) — and flat loading consumes 2× the output tokens.
- Warm starts use **52% fewer refinement iterations**; the fraction of proposed changes the agent keeps rises from 42% at low skill inventory to 85% once 50+ skills are available.

## Architecture

```
MetaAgent.run_all(competitions)                        haste/meta_agent.py
  │
  ├── Tag competitions by domain (tabular / vision / nlp)
  ├── For each competition:
  │     DomainAgent                                    haste/domain_agent.py
  │       ├── Competition understanding                haste/understanding/
  │       ├── Phase 0: cheap prototyping of approaches
  │       ├── Tiered refinement of top candidates
  │       └── Learnings → competition-tier skills
  ├── Skill promotion: competition → domain → global   haste/skills/extractor.py
  └── Next competition loads only its relevant tiers   haste/skills/store.py
```

Code experiments are executed by the coding agent (`haste/coding_agent/`), which drives either the `claude` CLI as a subprocess (default, no API billing) or the Claude Agent SDK. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for a full tour.

> **Note:** this is the code that produced the paper numbers, republished with modules reorganized into the `haste` package layout — the logic is unchanged.

## Requirements

- **Python ≥ 3.11**
- **[Claude CLI](https://docs.anthropic.com/en/docs/claude-code)** installed and authenticated — the default `cli` backend shells out to `claude -p` (no API key needed). The alternative `sdk` backend requires `ANTHROPIC_API_KEY`.
- **Kaggle API credentials** at `~/.kaggle/kaggle.json` (for downloading competition data via mle-bench).
- **git-lfs** (the mle-bench submodule stores some assets in LFS).
- Disk space for competition data (defaults to `~/.cache/mle-bench/data`).

## Installation

```bash
git clone --recurse-submodules https://github.com/yongbin4/HASTE.git
cd HASTE
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

The [openai/mle-bench](https://github.com/openai/mle-bench) benchmark is a git submodule pinned at `507f92e` and is imported via `sys.path` — do **not** pip-install it into this venv (its dependency set is much heavier than what the agent needs).

### Preparing MLE-bench data (separate venv)

Dataset preparation and grading run in their own environment:

```bash
python -m venv .venv-bench && source .venv-bench/bin/activate
pip install -e ./mle-bench "pandas>=2.2,<3.0"
mlebench prepare --lite          # or: mlebench prepare -c spaceship-titanic
```

> ⚠️ **Keep `pandas<3.0` in the grading environment.** pandas 3.0 changed `astype(str)` handling of NaN, which silently invalidates text-normalization-style graders.

## Quick start

Run a single competition with the CLI backend:

```bash
python run_mlebench.py --competition-id spaceship-titanic --backend cli --max-iterations 5
```

Outputs land under `mlebench_runs/<timestamp>/` (per-competition workspaces, logs, and a `submission.jsonl`). Grade from the bench venv:

```bash
cd mle-bench && mlebench grade \
    --submission ../mlebench_runs/<timestamp>/submission.jsonl \
    --output-dir ../mlebench_runs/<timestamp>/grading
```

## Reproducing the paper runs

Full MLE-bench Lite suite, paper configuration (condition D, 12 h/competition, 30-iteration budget):

```bash
export HASTE_CLAUDE_MODEL=claude-sonnet-4-6   # pin the model
export HASTE_CLAUDE_EFFORT=high               # pin reasoning effort
python run_mlebench.py \
    --competition-list mle-bench/experiments/splits/low.txt \
    --backend cli --condition D --max-time-hours 12
```

- **Cold start vs. warm start:** skills accumulate in `HASTE_SKILLS_DIR` (default `./skills`). Point it at a fresh directory for a cold-start run; reuse it across suites for warm-start transfer.
- **Skill-loading ablation:** the exact 159-skill inventory from the paper's tiered-vs-flat ablation ships in [`skill_snapshots/ablation_inventory/`](skill_snapshots/README.md) — copy it into `./skills` and run with (flat: `--flat-skills`) or without (tiered) scoping disabled.
- **No-skill ablation:** add `--skip-learnings` (disables learning production and skill promotion).

### System conditions

| Condition | System variant |
|-----------|----------------|
| `A` | Legacy baseline — linear refinement loop, no prototyping |
| `B` | Prototype + commit only (no tiered refinement) |
| `C` | Tiered refinement only (no prototyping) |
| `D` | **Full system** (default; paper headline) |
| `E` | Force-branch — always run top-2 candidates at full fidelity |

### Environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `HASTE_CLAUDE_MODEL` | *(unset — CLI default)* | Pin the model passed to `claude -p` (`--model`) |
| `HASTE_CLAUDE_EFFORT` | *(unset — CLI default)* | Pin reasoning effort: `low\|medium\|high\|xhigh\|max` |
| `HASTE_SKILLS_DIR` | `./skills` | Root of the 3-tier skill store |
| `ANTHROPIC_API_KEY` | — | SDK backend only |
| `C4_BACKEND` | `cli` | Coding-agent backend: `cli` or `sdk` |
| `C4_CLAUDE_BIN` | `claude` | Path to the claude CLI binary |
| `C4_MODEL`, `DEFAULT_MODEL`, `FAST_MODEL`, `C1_*_MODEL`, `META_AGENT_MODEL` | `claude-sonnet-4-6` | Per-component model overrides |
| `C4_MAX_RETRIES` | `3` | Coding-agent retry budget |
| `COMPETITION_TIME_LIMIT_HOURS` | `12` | Wall-clock budget per competition |
| `DEFAULT_TIMEOUT` | `3600` | Per-experiment timeout (seconds) |

See [.env.example](.env.example) for the full annotated list.

### Reproducibility notes

- **The 77.3% headline is a best-of-run result**, not a mean: the agent loop is nondeterministic (LLM sampling) and results also depend on the Claude model snapshot and CLI version in use, so expect individual reruns to vary around a lower average.
- The paper runs used Claude Sonnet 4.6 via the CLI backend; pin `HASTE_CLAUDE_MODEL` and `HASTE_CLAUDE_EFFORT` for controlled comparisons.
- Grading must run with `pandas<3.0` (see data-prep section above).

## Repository layout

```
├── run_mlebench.py        # entry point
├── haste/
│   ├── meta_agent.py            # orchestrator: domains, ordering, skill promotion
│   ├── domain_agent.py          # per-competition loop: understand → prototype → refine
│   ├── competition_tagger.py    # domain tagging
│   ├── llm_client.py            # all LLM calls (claude CLI subprocess)
│   ├── usage_tracker.py         # token/cost accounting
│   ├── skills/
│   │   ├── store.py             # 3-tier filesystem skill store
│   │   ├── schema.py            # skill/learning data model
│   │   └── extractor.py         # competition → domain → global promotion
│   ├── understanding/           # task profiling, CV strategy, baseline, template
│   └── coding_agent/            # experiment execution (cli/sdk backends)
├── skill_snapshots/       # the paper's 159-skill ablation inventory
├── tests/                 # pytest suite (unit tests run standalone)
├── docs/ARCHITECTURE.md
└── mle-bench/             # openai/mle-bench submodule (pinned)
```

## Tests

```bash
pytest tests/unit          # standalone: no claude CLI or data required
pytest                     # integration test self-skips without prepared data
ruff check src run_mlebench.py tests
```

## Citation

```bibtex
@article{kim2026haste,
  title   = {Why Solve It Twice? Hierarchical Accumulation of Skills for Transfer-Efficient ML Engineering},
  author  = {Kim, Yongbin and Talebirad, Yashar and Za{\"i}ane, Osmar R.},
  journal = {arXiv preprint arXiv:2606.30911},
  year    = {2026}
}
```

## License

MIT — see [LICENSE](LICENSE). The vendored [mle-bench](https://github.com/openai/mle-bench) submodule is MIT-licensed by OpenAI.
