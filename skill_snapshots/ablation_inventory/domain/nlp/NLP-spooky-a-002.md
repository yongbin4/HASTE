---
name: NLP-spooky-a-002
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- spooky-author-identification
status: domain
created: '2026-04-22'
---

# NLP-spooky-a-002

# Multi-Sample Dropout is a low-risk improvement for transformer classification heads

Replacing the standard single-dropout classification head with Multi-Sample Dropout (K=5 independent dropout masks, averaged logits) yields small but consistent gains on text classification. The technique adds negligible compute overhead, requires no hyperparameter search beyond choosing K, and can be applied as a drop-in replacement on any transformer encoder with a linear classification head.
