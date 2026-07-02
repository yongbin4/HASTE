---
name: TAB-leaf-cla-003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- leaf-classification
status: candidate
created: '2026-04-28'
---

# Supervised dimensionality reduction (LDA) does not improve Logistic Regression on pre-scaled numeric features

FAILURE: Replacing PCA(64) features with LDA features (up to 98 components) did not help LR — score went from 0.0514 to 0.0526. Dropping original features and training LR on only LDA components was even worse (0.1191). LR already learns optimal linear projections of the input during training; pre-projecting with LDA is redundant and loses information not captured in the first 98 discriminant directions. LDA feature engineering is redundant when paired with a linear model on already-informative features — use it only to feed non-linear models that struggle with high dimensionality.
