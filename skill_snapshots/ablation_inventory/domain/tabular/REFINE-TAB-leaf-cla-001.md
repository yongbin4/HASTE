---
name: REFINE-TAB-leaf-cla-001
domain: tabular
type: refinement_hint
evidence_count: 1
source_competitions:
- leaf-classification
status: domain
created: '2026-04-28'
hit_rate: 0.4444444444444444
---

# unknown model micro-tuning on tabular

High-value changes (KEPT):
  - [Tier 1] Switch from LightGBM to LDA (supervised dimensionality reduction to 98 component (-1.0795)
  - [Tier 1] Replace the blended ensemble with a standalone high-C Logistic Regression (C=500 (-0.5789)
  - [Tier 2] Replace fixed C=500 with a CV grid search over C ∈ logspace(1, 4, 30) ≈ [10, 14, (-0.0016)
  - [Tier 2] Tune LR regularization C via grid search over the existing 10-fold CV loop — rep (-0.0001)

Low-value changes (REVERTED — do not revisit):
  - Replace Logistic Regression with an SVM (RBF kernel) using CalibratedClassifierC
  - Replace unsupervised PCA(64) features with supervised LDA features (up to 98 com
  - Replace the single 75/25 train/val split with stratified 10-fold cross-validatio
  - Replace Logistic Regression with a small MLP (neural network) with heavy dropout
  - Drop the 192 original scaled features from the LR input — train LR on only the 9

Hit rate: 4/9 changes improved the score (44%)
Try these first: Switch from LightGBM to LDA (supervised , Replace the blended ensemble with a stan, Replace fixed C=500 with a CV grid searc
