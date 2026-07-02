---
name: TAB-nomad201-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-29'
---

# On small datasets (≤2500 rows), finer-grained structural features overfit even with CV

FAILURE: Decomposing aggregated nearest-neighbor features into per-element-type variants (e.g., separate Al-Al, Al-Ga, Al-In distances) hurt the score by +0.0001 and was reverted. Similarly, adding lattice parameter derivatives (a, b, c, angles, ratios) added +0.0001. With only 2400 training rows and already ~50+ PRDF bins, the additional feature dimensions introduced noise that 10-fold CV couldn't catch. When the row-to-feature ratio is already low (<50:1), prefer aggregate/compressed representations over element-wise decompositions. The PRDF features worked because they capture the same structural info in a fixed-dimension binned format rather than an element-count-dependent expansion.
