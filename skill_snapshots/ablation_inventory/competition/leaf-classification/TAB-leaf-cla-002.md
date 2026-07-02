---
name: TAB-leaf-cla-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: candidate
created: '2026-04-28'
---

# SVM probability calibration via CalibratedClassifierCV is unreliable for log-loss on many-class small datasets

FAILURE: SVM with RBF kernel using CalibratedClassifierCV scored 1.3822, far worse than plain Logistic Regression (0.0514). SVMs don't natively output probabilities; CalibratedClassifierCV fits a secondary model (Platt scaling or isotonic) on held-out folds, but with only ~10 samples per class the calibration set is too small to produce reliable probability estimates. This causes extreme log-loss penalties from confident wrong predictions. Avoid SVM+calibration when the metric is log-loss and samples-per-class is very low; prefer models with native probability outputs (LR, LightGBM).
