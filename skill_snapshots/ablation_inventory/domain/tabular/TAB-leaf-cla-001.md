---
name: TAB-leaf-cla-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: domain
created: '2026-04-28'
---

# TAB-leaf-cla-001

# Linear models (Logistic Regression) dominate tree-based and neural approaches on small-n, high-p, many-class tabular problems

When a tabular dataset has few rows relative to features and a large number of classes (e.g., n < 1000, p > 100, classes > 50), regularized Logistic Regression consistently outperforms gradient-boosted trees and neural networks. Tree models fragment the already-small sample across too many leaves and classes, while neural nets overfit. LR's implicit linearity acts as strong regularization in this regime. Prefer LR as the first-choice model family before attempting ensembles or deep models when these data characteristics hold.
