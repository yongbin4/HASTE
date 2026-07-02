---
name: TAB-nomad201-005
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: domain
created: '2026-04-16'
---

# TAB-nomad201-005

# Diminishing returns set in fast on small tabular datasets — switch strategy after 3-4 feature rounds

On small tabular datasets, feature engineering and hyperparameter tuning yield rapidly diminishing returns. Expect the first 3-4 kept experiments to capture the bulk of achievable improvement; subsequent iterations often produce marginal gains with frequent regressions. After 3-4 rounds of incremental feature work, switch to a qualitatively different strategy (ensembling, different model family, or target transformation) rather than continuing to iterate on features.
