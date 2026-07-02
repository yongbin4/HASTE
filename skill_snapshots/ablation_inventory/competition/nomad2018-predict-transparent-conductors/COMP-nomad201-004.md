---
name: COMP-nomad201-004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-16'
---

# Composition-weighted elemental property features (Magpie-style) are a reliable low-risk gain for materials tabular data

SUCCESS: Adding Magpie-style features — composition-weighted statistics (mean, std, min, max) of elemental properties (electronegativity, atomic radius, etc.) for the Al/Ga/In system — gave a consistent -0.0004 improvement without any regressions. Combined with simple structural descriptors (-0.0042) and refined element-pair PRDF (-0.0002), these composition features formed a reliable feature engineering stack. The key insight: for materials competitions, start with composition-weighted elemental properties before attempting geometry-derived features, since they're cheaper to compute and more numerically stable on small datasets.
