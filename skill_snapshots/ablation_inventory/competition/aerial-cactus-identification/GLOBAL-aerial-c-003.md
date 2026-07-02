---
name: GLOBAL-aerial-c-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: candidate
created: '2026-04-28'
---

# TTA and CV ensembles provide no lift when base model already saturates

FAILURE (wasted compute, not score regression): Both 8x TTA and 5-fold stratified CV ensemble added zero improvement over the single-model single-split baseline (all 1.0000 AUC-ROC). These techniques are variance-reduction strategies — they help when model predictions are noisy or the train/val split is unstable. When the base model already achieves near-perfect discrimination, the predictions have essentially zero variance, so averaging over folds or augmentations cannot improve them. Before investing in ensembling or TTA, check if the single-model val AUC is already ≥0.999. If so, these techniques will burn 5-8x compute for no gain. Redirect that budget to harder sub-problems or submit early.
