---
name: GLOBAL-jigsaw-t-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- jigsaw-toxic-comment-classification-challenge
status: candidate
created: '2026-04-27'
---

# First transformer fine-tuning attempt often fails — budget for a retry with conservative hyperparameters

The first DeBERTa fine-tuning attempt failed completely (score +0.0000, marked as failed), while the second attempt with explicit model size specification (base, not large) succeeded with +0.0119 improvement. This pattern — initial transformer failure followed by success after debugging model size, batch size, or learning rate — is common in time-constrained settings. When planning experiment iterations, assume the first transformer attempt may fail and reserve at least one additional iteration slot for a corrected retry. Specify model sizes explicitly rather than relying on defaults.
