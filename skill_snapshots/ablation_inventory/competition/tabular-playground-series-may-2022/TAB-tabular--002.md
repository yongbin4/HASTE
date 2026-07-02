---
name: TAB-tabular--002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-may-2022
status: candidate
created: '2026-04-30'
---

# Optuna HPO on LightGBM yields larger gains than ensembling additional model families

SUCCESS: Running ~50 Optuna trials with 3-fold CV on LightGBM hyperparameters produced a +0.0033 AUC-ROC improvement — the largest single-technique gain after the initial feature engineering. FAILURE: Adding CatBoost as a third model to the rank-average ensemble actually decreased AUC-ROC by -0.0006, despite CatBoost being a strong learner in its own right. The likely cause is that CatBoost's predictions were correlated enough with the existing LightGBM+XGBoost ensemble that the averaging diluted signal rather than adding diversity. Lesson: when the base model is already well-tuned, investing compute into HPO on a single strong model outperforms naively adding more model families to an ensemble. Only add ensemble members when they provide genuinely diverse predictions (e.g., different feature representations, not just different gradient boosting implementations).
