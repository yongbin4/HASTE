---
name: TAB-new-york-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: candidate
created: '2026-04-30'
---

# Log-transforming the target hurts RMSE on right-skewed fare data

FAILURE: Log-transforming the target (log1p/expm1) increased RMSE from 3.2401 to 3.3519 (+0.1118). RMSE penalizes large absolute errors quadratically, but log-transform compresses the high-fare region, so the model under-invests in predicting expensive rides accurately. When transformed back via expm1(), these under-predictions become large absolute errors that dominate RMSE. This is a known trap: log-transform optimizes something closer to RMSLE, not RMSE. Avoid log-target when the metric is RMSE and the distribution has a long right tail with high-value outliers that matter. Applies to: any regression task with RMSE metric and skewed targets (e.g., price prediction, demand forecasting). Experiment 5: +0.1118 delta, reverted.
