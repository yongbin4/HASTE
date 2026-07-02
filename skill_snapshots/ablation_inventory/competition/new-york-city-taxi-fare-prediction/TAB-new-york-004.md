---
name: TAB-new-york-004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: candidate
created: '2026-04-30'
---

# Scaling to full dataset with GPU LightGBM gives substantial gains on large tabular data

SUCCESS: Scaling from 10M to 55M training rows improved RMSE by 0.0855 (3.8028 → 3.7173). With 481GB RAM available and LightGBM's GPU mode, the full 55M-row dataset was tractable. On large-scale tabular competitions, using ALL available data is one of the highest-ROI moves — more impactful than most feature engineering attempts (airport distances: +0.0005, K-means: +0.0025, target encoding: -0.0044). Prioritize data scaling before feature engineering when the dataset is large and compute allows it. Experiment 7: -0.0855 delta, kept.
