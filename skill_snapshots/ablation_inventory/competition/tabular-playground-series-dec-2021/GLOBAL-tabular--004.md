---
name: GLOBAL-tabular--004
domain: global
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-dec-2021
status: candidate
created: '2026-04-25'
---

# XGBoost fold failures from missing minority classes require explicit stratification guards

FAILURE: In the Optuna tuning phase, XGBoost fold 5 collapsed to 0.01559 accuracy because class 4 was absent from the training subsample. When tuning on a 50K-row subsample with only 3 folds, rare classes can vanish entirely from a fold. Fix: always use StratifiedKFold (not KFold), verify min class count per fold exceeds zero before training, and when subsampling for tuning, use stratified sampling to preserve class proportions. This matters most for multiclass problems with imbalanced classes and subsampled tuning — common in competitions with large datasets where you tune on a subset for speed.
