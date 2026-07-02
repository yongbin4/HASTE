---
name: GLOBAL-spooky-a-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- spooky-author-identification
status: candidate
created: '2026-04-22'
---

# Scaling transformer backbone from base to large gives reliable gains on text classification with <20K samples

SUCCESS: Switching from DeBERTa-v3-base to DeBERTa-v3-large improved log-loss from 0.3268 to 0.3097 (delta=-0.0170) on a 19.6K-row dataset. Despite conventional wisdom that large models overfit small datasets, the 5-fold CV setup with proper learning rate tuning prevented overfitting. This suggests that for text classification tasks, the representational capacity of large models outweighs overfitting risk when proper cross-validation and early stopping are used. However, further scaling (adding ELECTRA-large as a 4th ensemble component) failed entirely, indicating that compute is better spent on diverse model architectures than on adding more same-paradigm large models.
