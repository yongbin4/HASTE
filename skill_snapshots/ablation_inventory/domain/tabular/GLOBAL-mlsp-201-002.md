---
name: GLOBAL-mlsp-201-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: domain
created: '2026-04-29'
---

# GLOBAL-mlsp-201-002

# Semi-supervised pseudo-labeling with pretrained models is high-ROI on very small datasets

When training data is extremely limited (low hundreds of rows), semi-supervised pseudo-labeling — using soft predictions on unlabeled/test data as additional training signal — can meaningfully boost performance on top of a pretrained model. The pretrained model provides enough signal for reliable pseudo-labels even with minimal supervised examples. Expect single-digit percentage-point gains in ranking metrics.
