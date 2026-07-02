---
name: TAB-new-york-005
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: candidate
created: '2026-04-30'
---

# Hand-crafted distance-to-landmark features add negligible value over raw lat/lon for tree models

FAILURE: Adding 8 airport distance features (distances to JFK, LGA, EWR for both pickup and dropoff, plus flags) gave only +0.0005 worse RMSE (3.2407 vs 3.2401, reverted). Despite airports being strong fare predictors conceptually, the tree model already captures these spatial regions via splits on lat/lon. Domain-knowledge features that are monotonic transforms of existing continuous features rarely help gradient-boosted trees. Save compute by testing such features only after exhausting data scaling and model tuning. Experiment 4: +0.0005 delta, reverted.
