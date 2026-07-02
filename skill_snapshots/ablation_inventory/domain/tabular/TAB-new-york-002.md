---
name: TAB-new-york-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: domain
created: '2026-04-30'
---

# TAB-new-york-002

# Pre-discretizing continuous features (clustering, binning) is redundant for tree-based models

FAILURE pattern: Adding K-means cluster IDs or other discretized versions of continuous features provides no benefit to gradient-boosted tree models (LightGBM, XGBoost). Trees already learn arbitrary axis-aligned partitions of continuous feature space via recursive splitting, so pre-discretization just adds redundant features and noise. This applies to geographic coordinates, numeric ranges, and other continuous inputs. Reserve discretization for linear models or neural networks that cannot natively learn step-function decision boundaries.
