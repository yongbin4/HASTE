---
name: TAB-new-york-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: domain
created: '2026-04-30'
---

# TAB-new-york-001

# Log-transforming the target can hurt RMSE on right-skewed regression targets

FAILURE pattern: When optimizing RMSE (which penalizes large absolute errors quadratically), applying log-transform to a right-skewed target compresses the high-value region. This causes the model to under-invest in accurately predicting large values, which are exactly the cases RMSE penalizes most. Only apply target transforms that align with the evaluation metric's error weighting — log-transform suits metrics like RMSLE or MAPE that penalize relative errors, not RMSE which penalizes absolute errors.
