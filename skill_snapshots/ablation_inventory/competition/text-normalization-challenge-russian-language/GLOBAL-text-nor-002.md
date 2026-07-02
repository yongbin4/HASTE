---
name: GLOBAL-text-nor-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-04-30'
---

# On massive-row datasets with deterministic mappings, lookup cascades beat model improvements

FAILURE: Five consecutive attempts to improve the ML component all failed — character n-gram features (HashingVectorizer), neighboring-token context features for LightGBM, class-agnostic lookup fallback with confidence filtering, predict_proba top-K search, and LightGBM hyperparameter tuning. With 9.5M rows and high lookup coverage, the residual error surface is tiny and concentrated on rare ambiguous tokens. Model improvements yielded negligible or negative delta because the errors they targeted were too sparse relative to the data volume. The failures suggest that once lookup coverage exceeds ~95%, further gains require targeted rule engineering for specific failure classes, not generic ML improvements.
