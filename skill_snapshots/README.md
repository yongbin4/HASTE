# Skill snapshots

## `ablation_inventory/` — the paper's 159-skill inventory

This is the exact, fixed skill inventory used in the paper's tiered-vs-flat-vs-empty
loading ablation (159 skills: 5 global, 46 domain, 108 competition-tier). Each file is
one plain-text skill with YAML frontmatter (name, domain, type, evidence count, source
competitions).

### Using it

The agent reads and **appends to** its skill directory during runs, so work on a copy:

```bash
cp -r skill_snapshots/ablation_inventory ./skills   # ./skills is gitignored
```

- **Tiered loading** (paper default): just run — agents load `global + domain/<theirs> + competition/<current>`.
- **Flat loading ablation**: add `--flat-skills` so every agent loads all tiers regardless of domain.
- **Empty ablation**: point `HASTE_SKILLS_DIR` at an empty directory.

To reproduce warm-start behavior instead, start from this inventory and let skills
accumulate across a competition list; for cold-start, use an empty `HASTE_SKILLS_DIR`.
