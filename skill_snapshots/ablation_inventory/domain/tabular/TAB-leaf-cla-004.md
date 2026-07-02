---
name: TAB-leaf-cla-004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: domain
created: '2026-04-24'
---

# TAB-leaf-cla-004

# Tree-based models (LightGBM/XGBoost) can hurt ensembles on wide, small datasets

When the number of features greatly exceeds the number of rows (p >> n), tree-based models tend to overfit by splitting on noise features, producing poorly-calibrated probability estimates that degrade ensemble quality. In this regime, prefer models with implicit or explicit regularization over feature count — e.g. linear models with L1/L2, KNN, or neural nets with dropout — as base learners. Only add tree models to the ensemble after confirming via OOF evaluation that they improve rather than hurt the combined score.
