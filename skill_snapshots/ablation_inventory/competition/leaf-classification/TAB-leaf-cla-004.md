---
name: TAB-leaf-cla-004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: candidate
created: '2026-04-24'
---

# Tree-based models (LightGBM/XGBoost) can hurt ensembles on wide, small tabular datasets

FAILURE: Adding LightGBM and XGBoost to the ensemble increased log-loss from 0.4516 to 0.5985 (+33%). With 990 rows and 192 features, tree-based models overfit badly — they split on noise features and produce poorly calibrated probability estimates for 99 classes. This is especially damaging in a probability-averaging ensemble because miscalibrated probabilities from overfitting trees drag down the entire ensemble's log-loss. Watch for this when: (1) n_samples < 2000, (2) n_features > 100, (3) n_classes is large, (4) the metric is log-loss (which harshly penalizes confident wrong predictions). Tree models may still work as stacking base learners with heavy regularization, but naive addition to averaging ensembles on small wide datasets is counterproductive.
