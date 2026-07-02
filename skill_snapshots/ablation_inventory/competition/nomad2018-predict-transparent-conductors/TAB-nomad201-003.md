---
name: TAB-nomad201-003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-29'
---

# Tree ensemble blending saturates at 3 models on small tabular datasets; neural nets add nothing

FAILURE: Adding a 4th ensemble member (MLP neural network) to LGB+XGB+CatBoost produced zero improvement (delta=+0.0000) and was reverted. Earlier, replacing a PyTorch NN entirely with tree models was neutral-to-positive. On a 2400-row regression task, neural networks lack the data to learn representations that tree models don't already capture from engineered features. Additionally, optimized blending weights over equal weights gave negligible gain (delta=-0.0000). For small tabular datasets, cap ensemble diversity at 3 gradient boosting variants (LightGBM, XGBoost, CatBoost) with equal or near-equal weights. Don't waste iterations on neural network ensemble members.
