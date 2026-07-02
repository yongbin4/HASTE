---
name: TAB-new-york-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: candidate
created: '2026-04-30'
---

# K-means geographic clusters are redundant for gradient-boosted trees on lat/lon

FAILURE: Adding ~30 K-means cluster features for pickup and dropoff locations gave +0.0025 worse RMSE (3.2426 vs 3.2401). Tree-based models (LightGBM, XGBoost) already learn arbitrary axis-aligned spatial partitions through recursive splits on latitude and longitude. K-means clusters add a pre-computed Voronoi partition that the model can learn on its own, so they contribute noise without new information. This likely applies broadly: avoid engineered clustering features when the underlying model can partition the feature space natively. Exception: clustering might help linear models or when lat/lon are very high-cardinality categorical (e.g., H3 hexes). Experiment 2: +0.0025 delta, reverted.
