---
name: TAB-new-york-003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: candidate
created: '2026-04-30'
---

# Target encoding geographic grids requires out-of-fold; naive version is catastrophic

FAILURE then PARTIAL SUCCESS: Naive target-encoded geographic grid features caused a catastrophic +0.4795 regression (3.7197 vs 3.2401) — likely severe target leakage where the model memorized per-cell averages. However, out-of-fold (OOF) target encoding of ~1km pickup/dropoff grid cells gave a small -0.0044 improvement (3.7129 vs 3.7173). The lesson is twofold: (1) target encoding on geographic grids MUST use OOF to avoid leakage, and (2) even done correctly the gains are marginal for tree models that can already partition space. Use OOF target encoding only as a late-stage incremental improvement, never as a core feature. Experiments 3 and 8.
