---
name: TAB-random-a-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: candidate
created: '2026-04-17'
---

# CatBoost with native categorical handling outperforms label-encoded tree models on mixed tabular+text data

Adding CatBoost as a second model with native categorical feature handling (no label encoding needed) improved AUC-ROC by +0.0146 (0.7770→0.7916). This suggests that for tabular datasets with categorical features, CatBoost's ordered target encoding handles categoricals more effectively than manual label encoding fed to other gradient boosting frameworks. This was a consistent improvement in the first experiment branch. In contrast, XGBoost added to the ensemble actually hurt performance significantly (-0.1046), likely because the ensemble weighting diluted the stronger CatBoost signal.
