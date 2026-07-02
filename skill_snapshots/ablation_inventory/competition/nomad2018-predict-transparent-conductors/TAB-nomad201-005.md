---
name: TAB-nomad201-005
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-16'
---

# Diminishing returns set in fast on small tabular datasets — switch strategy after 3-4 feature rounds

SUCCESS/FAILURE pattern: The first 4 kept experiments drove score from 0.0641→0.0582 (total -0.0059), but the next 8+ attempts collectively added only -0.0009 with many failures and reversions. The score trajectory clearly flattened after the ensemble + basic structural features were in place. On 2400-row datasets, the model saturates the learnable signal quickly. WHEN to apply: after 3-4 feature engineering rounds show shrinking deltas (<0.001), pivot to hyperparameter tuning or post-processing rather than adding more features, which at that point mostly add noise.
