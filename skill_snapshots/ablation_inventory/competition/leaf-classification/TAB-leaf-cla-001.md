---
name: TAB-leaf-cla-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: candidate
created: '2026-04-28'
---

# Logistic Regression dominates tree models and neural nets on small, high-dimensional, many-class tabular problems

SUCCESS: On leaf-classification (990 rows, 192 features, 99 classes), standalone Logistic Regression (C=500) scored 0.0514 log-loss, crushing both a LightGBM+LR blend (0.6303) and a heavily-regularized LightGBM (1.1325). An MLP with heavy dropout also failed (0.4780). With ~10 samples per class, tree-based models and neural nets lack the data to learn meaningful splits or weights, while LR leverages the already-informative continuous features directly. When you see row-count / num-classes < 20 and features are dense numeric, start with Logistic Regression rather than gradient boosting.
