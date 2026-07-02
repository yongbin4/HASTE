---
name: TAB-nomad201-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: domain
created: '2026-04-16'
---

# TAB-nomad201-001

# Stacked diverse-model ensemble is the highest-ROI single intervention for tabular regression

When working on tabular regression tasks, replacing a single gradient-boosted model with a stacked ensemble of diverse model families (e.g., LightGBM + CatBoost + ridge/elastic-net) consistently yields the largest single-step improvement. Prioritize this over extended feature engineering iterations. A simple two-layer stack (diverse base learners → linear meta-learner) is sufficient; more complex stacking architectures show diminishing returns.
