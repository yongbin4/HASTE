---
name: GLOBAL-leaf-cla-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: candidate
created: '2026-04-28'
---

# CV-based hyperparameter tuning yields diminishing returns once the correct model family is chosen

SUCCESS (marginal): Grid search over C ∈ logspace(1,4,30) improved LR from 0.0514 to 0.0498 — a real but small gain of 0.0016. A second round of CV tuning within 10-fold CV shaved another 0.0001 to 0.0528→0.0527. The model-family choice (LR over LightGBM) moved the score by 0.58; tuning C moved it by 0.002. Invest experiment budget in model selection first; tune hyperparameters only after the family is locked in, and don't expect more than a few percent relative improvement from tuning alone.
