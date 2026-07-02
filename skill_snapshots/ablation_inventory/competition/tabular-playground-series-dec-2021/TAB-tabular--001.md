---
name: TAB-tabular--001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-dec-2021
status: candidate
created: '2026-04-25'
---

# Stacked ensembles with heterogeneous weak learners underperform simpler homogeneous boosting ensembles on large tabular datasets

FAILURE: A 7-model stacked ensemble (ExtraTrees, RandomForest, 3×KNN variants, LinearSVC, RidgeOVR) with LogisticRegression meta-learner scored 0.9497 CV, far below a 3-model gradient boosting blend at 0.9616. The weak base models (KNN at 50-80%, LinearSVC at ~80%) dragged down the stack even with a meta-learner. On a 3.6M-row dataset with 54 features, diversity across model families did not compensate for the quality gap between strong and weak learners. This likely fails whenever the feature space has complex interactions that simple models cannot capture — the meta-learner inherits their blind spots. Stick to ensembling models of comparable individual strength (e.g., LightGBM + XGBoost + CatBoost all near 96%).
