---
name: REFINE-TAB-new-york-001
domain: tabular
type: refinement_hint
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: domain
created: '2026-04-30'
hit_rate: 0.3333333333333333
---

# unknown model micro-tuning on tabular

High-value changes (KEPT):
  - [Tier 1] Use all 55M training rows instead of 10M subsample. With 481GB RAM free and Ligh (-0.0855)
  - [Tier 1] Add out-of-fold target encoding of pickup/dropoff geographic grid cells (~1km re (-0.0044)

Low-value changes (REVERTED — do not revisit):
  - Add K-means geographic cluster features for pickup and dropoff locations (~30 cl
  - Add target-encoded geographic grid features. Discretize pickup and dropoff locat
  - Add 8 low-risk deterministic features to the XGBoost baseline: 6 individual airp
  - Log-transform the target variable: train on log1p(fare_amount) and expm1() predi

Hit rate: 2/6 changes improved the score (33%)
Try these first: Use all 55M training rows instead of 10M, Add out-of-fold target encoding of picku
