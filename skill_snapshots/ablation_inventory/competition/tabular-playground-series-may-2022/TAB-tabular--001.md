---
name: TAB-tabular--001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-may-2022
status: candidate
created: '2026-04-30'
---

# String columns should be decomposed into character-position features before modeling

SUCCESS: Decomposing the f_27 string column (10-character strings) into 10 separate ordinal-encoded character-position features produced the single largest score improvement in the competition (+0.0528 AUC-ROC over a plain LightGBM baseline). This unlocked the positional information embedded in the string that tree models cannot natively access. FAILURE: Treating these decomposed character features as LightGBM categorical features instead of ordinal-encoded integers hurt performance by -0.0005. The ordinal encoding preserved natural ordering that LightGBM could exploit via threshold splits, while categorical mode fragmented the feature space. Also, adding interaction features *between* the decomposed character columns hurt by -0.0009, suggesting the tree model already captured those interactions implicitly. Applies to any tabular dataset with fixed-length string or categorical-sequence columns.
