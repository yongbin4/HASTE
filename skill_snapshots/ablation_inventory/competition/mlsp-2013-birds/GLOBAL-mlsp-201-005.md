---
name: GLOBAL-mlsp-201-005
domain: global
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-29'
---

# Loss function engineering and stacking layers hurt on very small datasets

FAILURE: Both Asymmetric Loss (ASL) to address class imbalance (-0.0121) and a second-stage Logistic Regression stacking layer (-0.0215) degraded performance. With only 258 rows and 19 species (multi-label), there were too few positive examples per species for ASL's asymmetric weighting to converge reliably, and too few rows for a stacking layer to learn meaningful combinations without overfitting. When dataset size is under ~500 rows, prefer simpler losses (BCE) and direct predictions over meta-learning layers. Address class imbalance through data augmentation or pseudo-labeling (which worked: +0.0186) rather than loss function tricks.
