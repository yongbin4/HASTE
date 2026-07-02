---
name: TAB-random-a-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: domain
created: '2026-04-17'
---

# TAB-random-a-001

# Native categorical-handling models (e.g. CatBoost) outperform label-encoded tree ensembles on mixed tabular+text data

When a dataset contains high-cardinality categorical or text-derived features, models with built-in categorical support avoid information loss from label encoding and typically yield meaningful AUC gains. Add at least one such model to the ensemble rather than relying solely on LightGBM/XGBoost with manual encoding.
