---
name: TAB-tabular--004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-may-2022
status: candidate
created: '2026-04-30'
---

# Pairwise interaction features help only between original semantically meaningful features, not derived features

SUCCESS: Pairwise interaction features (products and absolute differences) on the top 6 original numerical features gave a small but consistent +0.0006 AUC-ROC improvement. FAILURE: Interaction features between the derived f_27 character-position features hurt by -0.0009. The distinction is that original features had independent semantic meaning, so their interactions captured genuine relationships. The derived character features were already positionally correlated (from the same source string), so their interactions added redundancy that the tree model could already capture via its own split logic. Rule of thumb: limit pairwise interactions to a small set of top-importance original features; avoid interactions between features that were derived from the same source.
