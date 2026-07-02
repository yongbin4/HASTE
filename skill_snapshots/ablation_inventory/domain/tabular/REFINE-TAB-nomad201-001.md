---
name: REFINE-TAB-nomad201-001
domain: tabular
type: refinement_hint
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: domain
created: '2026-04-29'
hit_rate: 0.4444444444444444
---

# unknown model micro-tuning on tabular

High-value changes (KEPT):
  - [Tier 1] Add per-element-pair Partial Radial Distribution Function (PRDF) features: bin p (-0.0064)
  - [Tier 1] Add XGBoost as a second model trained in the same 10-fold CV loop with matched h (-0.0006)
  - [Tier 1] Add CatBoost as a third ensemble member (LGB + XGB + CatBoost, equal-weight blen (-0.0001)
  - [Tier 1] Switch ensemble blending from equal-weight in original space to optimized-weight (-0.0000)

Low-value changes (REVERTED — do not revisit):
  - Add CatBoost as a third diverse base model with ordered boosting and replace the
  - Add per-element-type structural features: decompose the aggregated nearest-neigh
  - Add a multi-target MLP neural network as a 4th ensemble member. The MLP uses sha
  - Add lattice parameter features (a, b, c, alpha, beta, gamma) and derived feature
  - Reduce LightGBM and XGBoost learning rates from 0.02 to 0.01, increase max boost

Hit rate: 4/9 changes improved the score (44%)
Try these first: Add per-element-pair Partial Radial Dist, Add XGBoost as a second model trained in, Add CatBoost as a third ensemble member 
