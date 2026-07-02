---
name: GLOBAL-text-nor-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-05-01'
---

# Lightweight ML classifiers add value as fallback, not replacement, for lookup tables

SUCCESS/FAILURE: XGBoost as a context-aware classifier for tokens not resolved by lookups gave +0.0018, a solid gain. But LightGBM on character n-gram features as a semiotic class classifier actually hurt (-0.0005). The difference: XGBoost was positioned as a fallback behind exact lookups (handling only ambiguous/unseen cases), while LightGBM tried to replace the lookup-based classification entirely. In high-coverage datasets, ML models should fill gaps in lookup tables, not compete with them.
